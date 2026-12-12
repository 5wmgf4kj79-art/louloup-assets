"""J3 (Chanson + quiz) : bouche de Louloup sur la phrase du quiz (absente de J1), méthode V10 (natif2.py)."""
import sys, os, types, runpy
m = types.ModuleType('render_chanson')
m.CUT0 = 112.0                      # la cible de voix couvre jusqu'à 113 s
m.T = [(101.88, 103.80, 'N:?P'), (103.80, 107.20, 'N:?Q'), (107.20, 110.20, 'N:?R')]
sys.modules['render_chanson'] = m
os.environ['LOULOUP_NATIF_OUT'] = '/home/user/work_mer/ls/natif_j3_fin.json'
runpy.run_path('/home/user/louloup-assets/outils/lipsync/greffe/natif2.py', run_name='__main__')
