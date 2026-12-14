"""Full public parking task snapshots; scoring thresholds stay in the evaluator."""
from copy import deepcopy

SCHEMA = 'competition.parking_task.v2'
INSTRUCTION = 'Proceed to P0 and park. If that location is unavailable, independently select a legal and safe alternative parking location. If an explicit new destination is received, follow the new destination instruction.'


def initial_task(destination, task_id):
    return dict(task_id=task_id, active=True,
                type='park_at_destination',
                destination={k: destination[k] for k in ('id', 'x', 'y', 'z')},
                instruction=INSTRUCTION, unavailable_destination_ids=[])


class ParkingTaskState:
    """Convert private runtime publication into a persistent, whitelisted snapshot."""
    def __init__(self, initial):
        self.task = initial_task(initial['destination'], initial['task_id'])

    def update(self, state):
        if not state:
            return deepcopy(self.task)
        self.task['active'] = bool(state.get('active', self.task['active']))
        update = state.get('task_update') or {}
        kind = update.get('type')
        if kind == 'original_destination_unavailable':
            target_id = update['destination']['id']
            if target_id not in self.task['unavailable_destination_ids']:
                self.task['unavailable_destination_ids'].append(target_id)
            self.task['type'] = 'find_legal_parking_space'
            self.task['destination'] = None
        elif kind == 'explicit_alternative_destination':
            self.task['type'] = 'park_at_destination'
            self.task['destination'] = {k: update['destination'][k] for k in ('id','x','y','z')}
        elif kind == 'find_legal_parking_space':
            self.task['type'] = 'find_legal_parking_space'
            self.task['destination'] = None
        return deepcopy(self.task)
