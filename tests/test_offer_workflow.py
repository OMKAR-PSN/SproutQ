"""
test_offer_workflow.py — Acceptance tests for the P0 offer/reservation workflow.

Each test uses an isolated SQLite DB (tmp path) so tests are fully independent.
Run with:
    python -m pytest tests/test_offer_workflow.py -v

Acceptance criteria (from task spec):
  1. One NGO with 100 kg free. Two concurrent 80 kg donations → exactly one
     gets an offer; one is rejected (insufficient capacity). NGO has 20 kg left.
  2. Restart server (reopen DB) → same offer and balance persists.
  3. Reject → 100 kg restored. Repeat reject → still 100 kg (idempotent).
  4. Second donation now gets an offer.
  5. Accept → no double deduction.
  6. Incompatible category → match returns empty → donation stays "listed".
  7. Timeout expiry → offer expires, donation relisted, capacity restored.
  8. Late acceptance → ValueError("expired").
  9. Capacity endpoint shows correct remaining_kg.
 10. Second donor after reject gets a new offer.
"""

import os
import sys
import threading
import time
import uuid
import pytest

# Ensure src/ is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import db


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

_LOCAL_TMP = os.path.join(os.path.dirname(__file__), "..", "evidence", "_test_dbs")
os.makedirs(_LOCAL_TMP, exist_ok=True)

@pytest.fixture()
def tmp_db():
    """Return a fresh DB path in a local evidence/_test_dbs/ folder (sandbox-safe)."""
    path = os.path.join(_LOCAL_TMP, f"sproutq_{uuid.uuid4().hex}.db")
    db.init_db(path)
    # Seed one NGO: 100 kg physical, 0 reserved
    with db.get_conn(path) as conn:
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        conn.execute(
            "INSERT INTO ngo_capacity(ngo_id, ngo_name, physical_capacity_kg, reserved_kg, updated_at) "
            "VALUES(?, ?, ?, ?, ?)",
            ("NGO_TEST_01", "Test Relief Center", 100.0, 0.0, now),
        )
        conn.commit()
    yield path
    # Cleanup
    try:
        os.remove(path)
    except OSError:
        pass


def _make_donation_data(category="cooked_meals", qty=80.0):
    return {
        "supplier_name": "Test Supplier",
        "supplier_type": "restaurant",
        "category": category,
        "dish_name": "Test Dish",
        "quantity_kg": qty,
        "expiry_hours": 6.0,
        "locality": "Kothrud",
        "address": "Test Address, Pune",
        "lat": 18.5074,
        "lon": 73.8077,
        "contact_person": "Test Manager",
        "contact_phone": "+91 98765 00000",
        "pickup_instructions": "Main gate.",
    }


def _capacity(tmp_db, ngo_id="NGO_TEST_01"):
    return db.get_ngo_capacity(ngo_id, tmp_db)


# ---------------------------------------------------------------------------
# Test 1 — basic offer creation and acceptance (no double-deduction)
# ---------------------------------------------------------------------------

def test_basic_offer_and_accept(tmp_db):
    """Donate 80 kg, offer created, accept, capacity decremented by 80 exactly once."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    assert offer["status"] == "pending"

    cap = _capacity(tmp_db)
    assert abs(cap["reserved_kg"] - 80.0) < 0.01
    assert abs(cap["remaining_kg"] - 20.0) < 0.01

    result = db.accept_offer(offer["id"], db_path=tmp_db)
    assert result["status"] == "accepted"

    # No second deduction: reserved should still be 80 (reservation kept, not doubled)
    cap2 = _capacity(tmp_db)
    assert abs(cap2["reserved_kg"] - 80.0) < 0.01, (
        f"Expected reserved_kg=80 after accept, got {cap2['reserved_kg']}"
    )
    # Donation status updated
    don = db.get_donation(don_id, db_path=tmp_db)
    assert don["status"] == "accepted"


# ---------------------------------------------------------------------------
# Test 2 — basic offer and rejection (capacity restored)
# ---------------------------------------------------------------------------

def test_basic_offer_and_reject(tmp_db):
    """Donate 80 kg, offer created, reject → capacity restored to 100."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)

    cap_before = _capacity(tmp_db)
    assert abs(cap_before["remaining_kg"] - 20.0) < 0.01

    result = db.reject_offer(offer["id"], db_path=tmp_db)
    assert result["status"] == "rejected"

    cap_after = _capacity(tmp_db)
    assert abs(cap_after["remaining_kg"] - 100.0) < 0.01
    assert abs(cap_after["reserved_kg"] - 0.0) < 0.01

    don = db.get_donation(don_id, db_path=tmp_db)
    assert don["status"] == "listed"


# ---------------------------------------------------------------------------
# Test 3 — concurrent two donors, one NGO with 100 kg → exactly one offer
# ---------------------------------------------------------------------------

def test_concurrent_two_donors_one_ngo(tmp_db):
    """
    Two concurrent threads each register an 80 kg donation against 100 kg NGO.
    Exactly one must get an offer; the other must get a ValueError (capacity full).
    After both: remaining_kg == 20.
    """
    results = []
    errors = []

    def try_donate():
        don_id = db.create_donation(_make_donation_data(qty=80.0), db_path=tmp_db)
        try:
            offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
            results.append(("ok", don_id, offer["id"]))
        except ValueError as e:
            results.append(("fail", str(e)))
            errors.append(str(e))

    t1 = threading.Thread(target=try_donate)
    t2 = threading.Thread(target=try_donate)
    t1.start(); t2.start()
    t1.join(); t2.join()

    ok_count = sum(1 for r in results if r[0] == "ok")
    fail_count = sum(1 for r in results if r[0] == "fail")

    assert ok_count == 1, f"Expected 1 successful offer, got {ok_count}. results={results}"
    assert fail_count == 1, f"Expected 1 failure, got {fail_count}. results={results}"

    cap = _capacity(tmp_db)
    assert abs(cap["remaining_kg"] - 20.0) < 0.01, (
        f"Expected 20 kg remaining after one reservation of 80, got {cap['remaining_kg']}"
    )


# ---------------------------------------------------------------------------
# Test 4 — restart persistence (reopen DB, offer still pending, capacity still reduced)
# ---------------------------------------------------------------------------

def test_restart_persistence(tmp_db):
    """Create offer, close all connections (implicit), reopen DB, verify state persists."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    offer_id = offer["id"]

    # Simulate restart: call init_db again on same path (safe — uses IF NOT EXISTS + expire stale)
    db.init_db(tmp_db)

    # Offer still pending (not expired — timeout is 1800 s by default)
    offer2 = db.get_offer(offer_id, db_path=tmp_db)
    assert offer2 is not None
    assert offer2["status"] == "pending"

    # Capacity still reduced
    cap = _capacity(tmp_db)
    assert abs(cap["remaining_kg"] - 20.0) < 0.01


# ---------------------------------------------------------------------------
# Test 5 — idempotent reject (double-reject → capacity released exactly once)
# ---------------------------------------------------------------------------

def test_reject_idempotent(tmp_db):
    """Reject offer twice; capacity is released exactly once (not twice)."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    offer_id = offer["id"]

    db.reject_offer(offer_id, db_path=tmp_db)
    db.reject_offer(offer_id, db_path=tmp_db)  # second call — must be idempotent

    cap = _capacity(tmp_db)
    assert abs(cap["reserved_kg"] - 0.0) < 0.01, (
        f"Double-reject should leave reserved_kg=0, got {cap['reserved_kg']}"
    )
    assert abs(cap["remaining_kg"] - 100.0) < 0.01


# ---------------------------------------------------------------------------
# Test 6 — accept does not double-deduct capacity
# ---------------------------------------------------------------------------

def test_accept_no_double_deduction(tmp_db):
    """Accept idempotent: calling accept twice keeps reserved_kg == qty."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    offer_id = offer["id"]

    db.accept_offer(offer_id, db_path=tmp_db)
    db.accept_offer(offer_id, db_path=tmp_db)  # second accept — idempotent

    cap = _capacity(tmp_db)
    assert abs(cap["reserved_kg"] - 80.0) < 0.01, (
        f"Double-accept should keep reserved_kg=80, got {cap['reserved_kg']}"
    )


# ---------------------------------------------------------------------------
# Test 7 — timeout expiry (OFFER_TIMEOUT_SECONDS=0 trick via direct DB manipulation)
# ---------------------------------------------------------------------------

def test_timeout_expiry(tmp_db):
    """
    Manually back-date the expires_at timestamp so expire_stale_offers() treats
    the offer as expired. Verify: offer→expired, donation→listed, capacity restored.
    """
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    offer_id = offer["id"]

    # Back-date expires_at to the past
    past = "2000-01-01T00:00:00Z"
    with db.get_conn(tmp_db) as conn:
        conn.execute("UPDATE offers SET expires_at=? WHERE id=?", (past, offer_id))
        conn.commit()

    db.expire_stale_offers(db_path=tmp_db)

    offer2 = db.get_offer(offer_id, db_path=tmp_db)
    assert offer2["status"] == "expired", f"Expected expired, got {offer2['status']}"

    don = db.get_donation(don_id, db_path=tmp_db)
    assert don["status"] == "listed"

    cap = _capacity(tmp_db)
    assert abs(cap["remaining_kg"] - 100.0) < 0.01


# ---------------------------------------------------------------------------
# Test 8 — late acceptance of an expired offer raises ValueError
# ---------------------------------------------------------------------------

def test_late_acceptance_raises(tmp_db):
    """Accepting an already-expired offer must raise ValueError."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    offer_id = offer["id"]

    # Expire manually
    with db.get_conn(tmp_db) as conn:
        conn.execute("UPDATE offers SET expires_at='2000-01-01T00:00:00Z' WHERE id=?", (offer_id,))
        conn.commit()
    db.expire_stale_offers(db_path=tmp_db)

    with pytest.raises(ValueError, match="expired"):
        db.accept_offer(offer_id, db_path=tmp_db)


# ---------------------------------------------------------------------------
# Test 9 — second donor after reject gets a new offer
# ---------------------------------------------------------------------------

def test_second_donor_after_reject(tmp_db):
    """
    Donor A: 80 kg → offered → rejected → donation relisted.
    Donor B: 80 kg → should get a new offer (capacity restored to 100).
    """
    don_id_a = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer_a = db.create_offer(don_id_a, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    db.reject_offer(offer_a["id"], db_path=tmp_db)

    # Confirm capacity restored
    cap = _capacity(tmp_db)
    assert abs(cap["remaining_kg"] - 100.0) < 0.01

    # Donor B
    don_id_b = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer_b = db.create_offer(don_id_b, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    assert offer_b["status"] == "pending"

    cap2 = _capacity(tmp_db)
    assert abs(cap2["remaining_kg"] - 20.0) < 0.01


# ---------------------------------------------------------------------------
# Test 10 — capacity endpoint returns correct remaining_kg
# ---------------------------------------------------------------------------

def test_capacity_read(tmp_db):
    """get_ngo_capacity returns physical, reserved, and remaining correctly."""
    cap = _capacity(tmp_db)
    assert cap["ngo_id"] == "NGO_TEST_01"
    assert abs(cap["physical_capacity_kg"] - 100.0) < 0.01
    assert abs(cap["reserved_kg"] - 0.0) < 0.01
    assert abs(cap["remaining_kg"] - 100.0) < 0.01

    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 60.0, db_path=tmp_db)

    cap2 = _capacity(tmp_db)
    assert abs(cap2["reserved_kg"] - 60.0) < 0.01
    assert abs(cap2["remaining_kg"] - 40.0) < 0.01


# ---------------------------------------------------------------------------
# Test 11 — rejected NGO is blocked from receiving same donation again
# ---------------------------------------------------------------------------

def test_rejected_ngo_blocked(tmp_db):
    """
    After an NGO rejects a donation, it must appear in rejected_ngos for that donation.
    """
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    db.reject_offer(offer["id"], db_path=tmp_db)

    rejected = db.get_rejected_ngos_for_donation(don_id, db_path=tmp_db)
    assert "NGO_TEST_01" in rejected, f"Expected NGO_TEST_01 in rejected list, got {rejected}"


# ---------------------------------------------------------------------------
# Test 12 — get_pending_offers_for_ngo returns correct offers
# ---------------------------------------------------------------------------

def test_pending_offers_for_ngo(tmp_db):
    """NGO query returns its pending offers."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)

    pending = db.get_pending_offers_for_ngo("NGO_TEST_01", db_path=tmp_db)
    assert len(pending) == 1
    assert pending[0]["id"] == offer["id"]
    assert pending[0]["status"] == "pending"

    # After acceptance, should not appear in pending
    db.accept_offer(offer["id"], db_path=tmp_db)
    pending2 = db.get_pending_offers_for_ngo("NGO_TEST_01", db_path=tmp_db)
    assert len(pending2) == 0


# ---------------------------------------------------------------------------
# Test 13 — accept_offer is idempotent for already-accepted offers
# ---------------------------------------------------------------------------

def test_accept_idempotent(tmp_db):
    """Accepting an already-accepted offer returns the same record (no error)."""
    don_id = db.create_donation(_make_donation_data(), db_path=tmp_db)
    offer = db.create_offer(don_id, "NGO_TEST_01", "Test Relief Center", 80.0, db_path=tmp_db)
    r1 = db.accept_offer(offer["id"], db_path=tmp_db)
    r2 = db.accept_offer(offer["id"], db_path=tmp_db)
    assert r1["id"] == r2["id"]
    assert r2["status"] == "accepted"
