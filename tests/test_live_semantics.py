import sys
from types import SimpleNamespace
from unittest.mock import patch
import pytest
sys.path.insert(0,'src')
import api, classical_solver, quantum_solver

def fixture():
 return {'sources':[dict(id='S',category='produce',quantity_kg=10,expiry_hours=24,lat=0,lon=0)],'ngos':[dict(id='N',accepted_categories=['produce'],demand_kg=10,storage_capacity_kg=5,priority=1,lat=0,lon=100)]}

def test_negative_utility_not_absolute():
 inst=fixture()
 result=SimpleNamespace(x=[1],variable_names=['x_S_N'],fval=-99,status=SimpleNamespace(name='SUCCESS'))
 with patch.object(quantum_solver,'_QISKIT_AVAILABLE',True),patch.object(quantum_solver,'solve_qaoa',return_value=(result,.1)):
  r=api._run_quantum_solver(inst,1,None)
 assert r['status']=='SUCCESS'
 assert r['objective_value']<0
 assert r['objective_value']==r['allocation_utility']==r['penalized_objective']
 assert r['solver_reported_objective']==-99

@pytest.mark.parametrize('error,status',[(RuntimeError('failure'),'SOLVER_FAILED'),(ZeroDivisionError(),'EXECUTION_ERROR')])
def test_failure_not_missing(error,status):
 with patch.object(quantum_solver,'_QISKIT_AVAILABLE',True),patch.object(quantum_solver,'solve_qaoa',side_effect=error):
  r=api._run_quantum_solver(fixture(),1,None)
 assert r['status']==status
 assert r['objective_value'] is None

def test_unknown_model():
 with pytest.raises(ValueError): api._run_classical_solver(fixture(),None,'typo')

@pytest.mark.parametrize('indicator,kg',[(.5,10),(1,5),(2,10)])
def test_binary_boundary(indicator,kg):
 r=classical_solver.validator.validate_allocation(fixture(),[dict(source='S',ngo='N',indicator=indicator,kg=kg)],model_type='binary_baseline')
 assert not r['is_valid']

def test_capacity_blocks_whole_batch():
 inst=fixture();inst['ngos'][0]['lon']=0
 r=api._run_classical_solver(inst,None,'binary_capacity')
 assert r['status']=='Optimal' and r['total_shipped_kg']==0

@pytest.mark.parametrize('change',['expired','no_pairs','zero'])
def test_empty_allocations(change):
 inst=fixture()
 if change=='expired':inst['sources'][0]['expiry_hours']=0
 if change=='no_pairs':inst['ngos'][0]['accepted_categories']=[]
 if change=='zero':inst['sources'][0]['quantity_kg']=0
 r=api._run_classical_solver(inst,None,'continuous')
 assert r['assignments']==[]
