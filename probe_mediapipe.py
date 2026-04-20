import mediapipe as mp
print('modfile=', getattr(mp, '__file__', None))
print('modname=', mp.__name__)
print('has_solutions=', hasattr(mp, 'solutions'))
print('attrs=', [a for a in dir(mp) if a.startswith('sol') or a.startswith('hands')][:50])
