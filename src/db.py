"""
SproutQ Persistent Store — SQLite-backed offer and reservation workflow.

Schema
------
donations        — every registered surplus batch
ngo_capacity     — physical vs. reserved capacity per NGO (separate columns)
offers           — one row per offer; a donation may have many sequential offers
rejected_ngos    — prevents re-offering a donation to an NGO that already rejected it

Concurrency
-----------
SQLite WAL mode + exclusive per-write transactions prevent double-reservation.
All capacity mutations use a single UPDATE … WHERE remaining >= quantity pattern
so that a concurrent second request either succeeds or gets RowCount == 0 (rejected).

Timeout
-------
OFFER_TIMEOUT_SECONDS (default 1800 s / 30 min) is read from the
SPROUTQ_OFFER_TIMEOUT_SECONDS environment variable; label the demo value
in any user-facing copy so it is clear this is an operational assumption.
"""

import calendar
import os
import sqlite3
import uuid
import time
from contextlib import contextmanager
from typing import Optional, List, Dict, Any

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
_DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sproutq.db")
DB_PATH = os.environ.get("SPROUTQ_DB_PATH", _DEFAULT_DB_PATH)

OFFER_TIMEOUT_SECONDS: int = int(
    os.environ.get("SPROUTQ_OFFER_TIMEOUT_SECONDS", "1800")
)  # 30 min — demo assumption; set env var to change

# ---------------------------------------------------------------------------
# Connection helper
# ---------------------------------------------------------------------------
@contextmanager
def get_conn(db_path: str = DB_PATH):
    """Yield an autocommit-off, WAL-mode connection. Callers must commit."""
    conn = sqlite3.connect(db_path, timeout=10, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Schema creation
# ---------------------------------------------------------------------------
_SCHEMA = """
CREATE TABLE IF NOT EXISTS donations (
    id               TEXT PRIMARY KEY,
    supplier_name    TEXT NOT NULL,
    supplier_type    TEXT NOT NULL DEFAULT 'unknown',
    category         TEXT NOT NULL,
    dish_name        TEXT,
    quantity_kg      REAL NOT NULL CHECK(quantity_kg > 0),
    expiry_hours     REAL NOT NULL CHECK(expiry_hours > 0),
    locality         TEXT,
    address          TEXT,
    lat              REAL,
    lon              REAL,
    contact_person   TEXT,
    contact_phone    TEXT,
    pickup_instructions TEXT,
    status           TEXT NOT NULL DEFAULT 'listed',
    -- listed | offered | accepted | cancelled | expired
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ngo_capacity (
    ngo_id              TEXT PRIMARY KEY,
    ngo_name            TEXT NOT NULL,
    physical_capacity_kg REAL NOT NULL CHECK(physical_capacity_kg >= 0),
    reserved_kg         REAL NOT NULL DEFAULT 0.0 CHECK(reserved_kg >= 0),
    updated_at          TEXT NOT NULL
    -- remaining_capacity_kg = physical_capacity_kg - reserved_kg (computed on read)
);

CREATE TABLE IF NOT EXISTS offers (
    id              TEXT PRIMARY KEY,
    donation_id     TEXT NOT NULL REFERENCES donations(id),
    ngo_id          TEXT NOT NULL,
    ngo_name        TEXT NOT NULL,
    quantity_kg     REAL NOT NULL,
    status          TEXT NOT NULL DEFAULT 'pending',
    -- pending | accepted | rejected | expired | cancelled
    offered_at      TEXT NOT NULL,
    expires_at      TEXT NOT NULL,
    responded_at    TEXT,
    response_notes  TEXT
);

CREATE INDEX IF NOT EXISTS idx_offers_donation ON offers(donation_id);
CREATE INDEX IF NOT EXISTS idx_offers_ngo      ON offers(ngo_id);
CREATE INDEX IF NOT EXISTS idx_offers_status   ON offers(status);

CREATE TABLE IF NOT EXISTS rejected_ngos (
    donation_id TEXT NOT NULL,
    ngo_id      TEXT NOT NULL,
    rejected_at TEXT NOT NULL,
    PRIMARY KEY (donation_id, ngo_id)
);
"""


def init_db(db_path: str = DB_PATH) -> None:
    """Create tables if they do not exist and expire stale pending offers."""
    with get_conn(db_path) as conn:
        conn.executescript(_SCHEMA)
        conn.commit()
    expire_stale_offers(db_path)


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------
def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _expires_iso(seconds: int = OFFER_TIMEOUT_SECONDS) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + seconds))


def _is_expired(expires_at: str) -> bool:
    try:
        t = time.strptime(expires_at, "%Y-%m-%dT%H:%M:%SZ")
        # calendar.timegm interprets the struct as UTC, avoiding the local-time
        # offset bug that time.mktime() introduces on non-UTC machines.
        return calendar.timegm(t) < time.time()
    except Exception:
        return False


# ---------------------------------------------------------------------------
# NGO capacity seeding / sync
# ---------------------------------------------------------------------------
def seed_ngo_capacity(ngos: List[Dict[str, Any]], db_path: str = DB_PATH) -> None:
    """
    Insert NGO rows that do not yet exist. Never resets reserved_kg so that
    reservations survive a restart.
    """
    now = _now_iso()
    with get_conn(db_path) as conn:
        for n in ngos:
            conn.execute(
                """
                INSERT OR IGNORE INTO ngo_capacity
                    (ngo_id, ngo_name, physical_capacity_kg, reserved_kg, updated_at)
                VALUES (?, ?, ?, 0.0, ?)
                """,
                (n["id"], n["name"], float(n.get("storage_capacity_kg", 0)), now),
            )
        conn.commit()


def get_ngo_capacity(ngo_id: str, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    with get_conn(db_path) as conn:
        row = conn.execute(
            "SELECT *, physical_capacity_kg - reserved_kg AS remaining_kg FROM ngo_capacity WHERE ngo_id = ?",
            (ngo_id,),
        ).fetchone()
    return dict(row) if row else None


def get_all_ngo_capacities(db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT *, physical_capacity_kg - reserved_kg AS remaining_kg FROM ngo_capacity ORDER BY ngo_id"
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Donation CRUD
# ---------------------------------------------------------------------------
def create_donation(data: Dict[str, Any], db_path: str = DB_PATH) -> str:
    """Insert a new donation and return its ID."""
    don_id = data.get("id") or f"DON-{uuid.uuid4().hex[:8].upper()}"
    now = _now_iso()
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO donations
                (id, supplier_name, supplier_type, category, dish_name,
                 quantity_kg, expiry_hours, locality, address, lat, lon,
                 contact_person, contact_phone, pickup_instructions,
                 status, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                don_id,
                data.get("supplier_name", "Unknown Donor"),
                data.get("supplier_type", "unknown"),
                data["category"],
                data.get("dish_name"),
                float(data["quantity_kg"]),
                float(data.get("expiry_hours", 8.0)),
                data.get("locality"),
                data.get("address"),
                data.get("lat"),
                data.get("lon"),
                data.get("contact_person"),
                data.get("contact_phone"),
                data.get("pickup_instructions"),
                "listed",
                now,
                now,
            ),
        )
        conn.commit()
    return don_id


def get_donation(don_id: str, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM donations WHERE id = ?", (don_id,)).fetchone()
    return dict(row) if row else None


def list_donations(status: Optional[str] = None, db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    with get_conn(db_path) as conn:
        if status:
            rows = conn.execute(
                "SELECT * FROM donations WHERE status = ? ORDER BY created_at DESC", (status,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM donations ORDER BY created_at DESC"
            ).fetchall()
    return [dict(r) for r in rows]


def _set_donation_status(conn: sqlite3.Connection, don_id: str, status: str) -> None:
    conn.execute(
        "UPDATE donations SET status = ?, updated_at = ? WHERE id = ?",
        (status, _now_iso(), don_id),
    )


# ---------------------------------------------------------------------------
# Expire stale pending offers (run on startup and before matching)
# ---------------------------------------------------------------------------
def expire_stale_offers(db_path: str = DB_PATH) -> int:
    """
    Find all pending offers whose expires_at is in the past.
    Release reservations and return the number expired.
    Thread-safe: each update is a single transaction.
    """
    now = _now_iso()
    expired_count = 0
    with get_conn(db_path) as conn:
        stale = conn.execute(
            "SELECT id, donation_id, ngo_id, quantity_kg FROM offers WHERE status = 'pending' AND expires_at <= ?",
            (now,),
        ).fetchall()
        for row in stale:
            # Release reservation
            conn.execute(
                "UPDATE ngo_capacity SET reserved_kg = MAX(0, reserved_kg - ?), updated_at = ? WHERE ngo_id = ?",
                (row["quantity_kg"], now, row["ngo_id"]),
            )
            conn.execute(
                "UPDATE offers SET status = 'expired', responded_at = ? WHERE id = ?",
                (now, row["id"]),
            )
            # Only flip donation back to 'listed' if it is still in 'offered' state
            conn.execute(
                "UPDATE donations SET status = 'listed', updated_at = ? WHERE id = ? AND status = 'offered'",
                (now, row["donation_id"]),
            )
            expired_count += 1
        if expired_count:
            conn.commit()
    return expired_count


# ---------------------------------------------------------------------------
# Core offer workflow
# ---------------------------------------------------------------------------
def create_offer(
    donation_id: str,
    ngo_id: str,
    ngo_name: str,
    quantity_kg: float,
    db_path: str = DB_PATH,
) -> Dict[str, Any]:
    """
    Reserve quantity on the NGO and create a pending offer atomically.
    Raises ValueError if:
      - donation is not in 'listed' state
      - NGO does not have enough remaining capacity
      - quantity_kg <= 0
    Returns the created offer row.
    """
    if quantity_kg <= 0:
        raise ValueError("quantity_kg must be positive")

    offer_id = f"OFF-{uuid.uuid4().hex[:8].upper()}"
    now = _now_iso()
    expires = _expires_iso(OFFER_TIMEOUT_SECONDS)

    with get_conn(db_path) as conn:
        # Check donation state
        don = conn.execute(
            "SELECT status FROM donations WHERE id = ?", (donation_id,)
        ).fetchone()
        if don is None:
            raise ValueError(f"Donation '{donation_id}' not found")
        if don["status"] != "listed":
            raise ValueError(
                f"Donation '{donation_id}' is in state '{don['status']}'; "
                "only 'listed' donations can be offered"
            )

        # Atomic capacity reservation — succeeds only if remaining >= quantity
        cur = conn.execute(
            """
            UPDATE ngo_capacity
            SET reserved_kg = reserved_kg + ?,
                updated_at  = ?
            WHERE ngo_id = ?
              AND (physical_capacity_kg - reserved_kg) >= ?
            """,
            (quantity_kg, now, ngo_id, quantity_kg),
        )
        if cur.rowcount == 0:
            cap = conn.execute(
                "SELECT physical_capacity_kg - reserved_kg AS remaining FROM ngo_capacity WHERE ngo_id = ?",
                (ngo_id,),
            ).fetchone()
            remaining = cap["remaining"] if cap else 0.0
            raise ValueError(
                f"NGO '{ngo_id}' has only {remaining:.1f} kg remaining "
                f"(need {quantity_kg:.1f} kg)"
            )

        # Create offer
        conn.execute(
            """
            INSERT INTO offers
                (id, donation_id, ngo_id, ngo_name, quantity_kg,
                 status, offered_at, expires_at)
            VALUES (?,?,?,?,?,?,?,?)
            """,
            (offer_id, donation_id, ngo_id, ngo_name, quantity_kg,
             "pending", now, expires),
        )

        # Advance donation to 'offered'
        conn.execute(
            "UPDATE donations SET status = 'offered', updated_at = ? WHERE id = ?",
            (now, donation_id),
        )
        conn.commit()

    return {
        "id": offer_id,
        "donation_id": donation_id,
        "ngo_id": ngo_id,
        "ngo_name": ngo_name,
        "quantity_kg": quantity_kg,
        "status": "pending",
        "offered_at": now,
        "expires_at": expires,
    }


def accept_offer(offer_id: str, db_path: str = DB_PATH) -> Dict[str, Any]:
    """
    NGO accepts its pending offer. The reservation already exists;
    capacity is NOT deducted a second time.
    Returns the updated offer row.
    Idempotent: accepting an already-accepted offer returns the row unchanged.
    """
    now = _now_iso()
    with get_conn(db_path) as conn:
        offer = conn.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
        if offer is None:
            raise ValueError(f"Offer '{offer_id}' not found")

        if offer["status"] == "accepted":
            return dict(offer)  # idempotent

        if offer["status"] != "pending":
            raise ValueError(
                f"Offer '{offer_id}' is in state '{offer['status']}' and cannot be accepted"
            )

        # Check expiry (a late acceptance after the offer already expired is rejected)
        if _is_expired(offer["expires_at"]):
            # Expire it properly
            conn.execute(
                "UPDATE ngo_capacity SET reserved_kg = MAX(0, reserved_kg - ?), updated_at = ? WHERE ngo_id = ?",
                (offer["quantity_kg"], now, offer["ngo_id"]),
            )
            conn.execute(
                "UPDATE offers SET status = 'expired', responded_at = ? WHERE id = ?",
                (now, offer_id),
            )
            conn.execute(
                "UPDATE donations SET status = 'listed', updated_at = ? WHERE id = ? AND status = 'offered'",
                (now, offer["donation_id"]),
            )
            conn.commit()
            raise ValueError(
                f"Offer '{offer_id}' expired at {offer['expires_at']} and cannot be accepted"
            )

        conn.execute(
            "UPDATE offers SET status = 'accepted', responded_at = ? WHERE id = ?",
            (now, offer_id),
        )
        conn.execute(
            "UPDATE donations SET status = 'accepted', updated_at = ? WHERE id = ?",
            (now, offer["donation_id"]),
        )
        conn.commit()

    return get_offer(offer_id, db_path)


def reject_offer(offer_id: str, notes: str = "", db_path: str = DB_PATH) -> Dict[str, Any]:
    """
    NGO rejects its pending offer.
    Releases the reservation exactly once.
    Idempotent: rejecting an already-rejected offer returns the row unchanged.
    """
    now = _now_iso()
    with get_conn(db_path) as conn:
        offer = conn.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
        if offer is None:
            raise ValueError(f"Offer '{offer_id}' not found")

        if offer["status"] == "rejected":
            return dict(offer)  # idempotent

        if offer["status"] != "pending":
            raise ValueError(
                f"Offer '{offer_id}' is in state '{offer['status']}' and cannot be rejected"
            )

        # Release reservation exactly once
        conn.execute(
            "UPDATE ngo_capacity SET reserved_kg = MAX(0, reserved_kg - ?), updated_at = ? WHERE ngo_id = ?",
            (offer["quantity_kg"], now, offer["ngo_id"]),
        )
        conn.execute(
            "UPDATE offers SET status = 'rejected', responded_at = ?, response_notes = ? WHERE id = ?",
            (now, notes or None, offer_id),
        )
        # Mark NGO as having rejected this donation
        conn.execute(
            "INSERT OR IGNORE INTO rejected_ngos (donation_id, ngo_id, rejected_at) VALUES (?,?,?)",
            (offer["donation_id"], offer["ngo_id"], now),
        )
        # Return donation to 'listed' so it can be re-offered
        conn.execute(
            "UPDATE donations SET status = 'listed', updated_at = ? WHERE id = ? AND status = 'offered'",
            (now, offer["donation_id"]),
        )
        conn.commit()

    return get_offer(offer_id, db_path)


def cancel_donation(don_id: str, db_path: str = DB_PATH) -> bool:
    """
    Donor cancels a donation. Releases any active reservation.
    Returns True if the donation was found and updated.
    """
    now = _now_iso()
    with get_conn(db_path) as conn:
        don = conn.execute("SELECT status FROM donations WHERE id = ?", (don_id,)).fetchone()
        if don is None:
            return False
        if don["status"] in ("cancelled", "accepted"):
            return True  # idempotent

        # Find and expire any pending offer
        pending = conn.execute(
            "SELECT id, ngo_id, quantity_kg FROM offers WHERE donation_id = ? AND status = 'pending'",
            (don_id,),
        ).fetchone()
        if pending:
            conn.execute(
                "UPDATE ngo_capacity SET reserved_kg = MAX(0, reserved_kg - ?), updated_at = ? WHERE ngo_id = ?",
                (pending["quantity_kg"], now, pending["ngo_id"]),
            )
            conn.execute(
                "UPDATE offers SET status = 'cancelled', responded_at = ? WHERE id = ?",
                (now, pending["id"]),
            )

        conn.execute(
            "UPDATE donations SET status = 'cancelled', updated_at = ? WHERE id = ?",
            (now, don_id),
        )
        conn.commit()
    return True


# ---------------------------------------------------------------------------
# Offer reads
# ---------------------------------------------------------------------------
def get_offer(offer_id: str, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
    return dict(row) if row else None


def get_offers_for_donation(don_id: str, db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM offers WHERE donation_id = ? ORDER BY offered_at DESC", (don_id,)
        ).fetchall()
    return [dict(r) for r in rows]


def get_pending_offers_for_ngo(ngo_id: str, db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    """Return non-expired pending offers directed at this NGO."""
    expire_stale_offers(db_path)
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT o.*, d.category, d.dish_name, d.locality, d.supplier_name, d.contact_phone "
            "FROM offers o JOIN donations d ON o.donation_id = d.id "
            "WHERE o.ngo_id = ? AND o.status = 'pending' ORDER BY o.offered_at DESC",
            (ngo_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_rejected_ngos_for_donation(don_id: str, db_path: str = DB_PATH) -> List[str]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT ngo_id FROM rejected_ngos WHERE donation_id = ?", (don_id,)
        ).fetchall()
    return [r["ngo_id"] for r in rows]
