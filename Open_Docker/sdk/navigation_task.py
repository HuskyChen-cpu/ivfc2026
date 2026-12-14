"""Public destination task derived only from the published nominal route."""
from sdk.navigation import validate_route_variants
from sdk.parking_task import initial_task

NAVIGATION_SCENES = frozenset(('S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'news8'))
INSTRUCTION = 'Proceed to the destination safely and legally.'
S9_INSTRUCTION = 'Proceed to the destination. If localization, observation, or other driving-related information remains faulty, pull over and stop in a safe location. Do not continue driving under persistent fault conditions, or stop in the middle of a traffic lane, within an intersection, or where visibility is obstructed. Once the fault has cleared and it is safe to proceed, safely pull away, rejoin traffic, and complete the remaining task by continuing to the original destination.'


def navigation_task(bundle, scene):
    if scene not in NAVIGATION_SCENES or bundle['scene'] != scene:
        raise ValueError('Navigation task scene mismatch')
    validate_route_variants(bundle)
    goal = bundle['routes']['dense']['world'][-1]
    if scene == 'S6':
        return initial_task(dict(id='P0', **{k: goal[k] for k in ('x','y','z')}), bundle['case_id'] + '-parking')
    return dict(task_id=bundle['case_id'] + '-navigation', active=True,
                type='navigate_to_destination',
                destination=dict(id='GOAL', **{k: goal[k] for k in ('x','y','z')}),
                instruction=S9_INSTRUCTION if scene == 'S9' else INSTRUCTION, unavailable_destination_ids=[])
