from app.schemas.coach import (
    CoachEvent,
    CoachEventType,
    FormIssueCode,
)

from app.schemas.websocket import (
    WorkoutSetStartedMessage,
    WorkoutSessionDetectionMessage,
    WorkoutSessionStoppedMessage,
)


class CoachEventTracker:

    def __init__(self):

        self._missing_pose = False

    def reset(self) -> None:

        self._missing_pose = False

    def events_for(
        self,
        response,
    ) -> list[CoachEvent]:

        if isinstance(
            response,
            WorkoutSetStartedMessage,
        ):

            self.reset()

            return self._start_events(response)

        if isinstance(
            response,
            WorkoutSessionDetectionMessage,
        ):

            return self._detection_events(response)

        if isinstance(
            response,
            WorkoutSessionStoppedMessage,
        ):

            self.reset()

        return []

    def _start_events(
        self,
        response: WorkoutSetStartedMessage,
    ) -> list[CoachEvent]:

        progress = response.progress

        if progress.current_set_number is None:

            return []

        if (
            progress.current_set_number == 1
            and progress.current_set_reps == 0
            and progress.sets_completed == 0
        ):

            event_type = CoachEventType.WORKOUT_STARTED

        else:

            event_type = CoachEventType.SET_STARTED

        return [
            CoachEvent(
                event_type=event_type,
                session_id=response.session_id,
                set_id=response.set_id,
                exercise_slug=progress.exercise_slug,
                set_number=progress.current_set_number,
                target_sets=progress.target_sets,
                sets_completed=progress.sets_completed,
                completed_reps=progress.current_set_reps,
                target_reps=progress.reps_per_set,
            )
        ]

    def _detection_events(
        self,
        response: WorkoutSessionDetectionMessage,
    ) -> list[CoachEvent]:

        progress = response.progress

        # Give workout completion the highest priority.
        if response.workout_completed:

            self.reset()

            return [
                CoachEvent(
                    event_type=(
                        CoachEventType.WORKOUT_COMPLETED
                    ),
                    session_id=response.session_id,
                    set_id=response.set_id,
                    exercise_slug=progress.exercise_slug,
                    set_number=progress.target_sets,
                    target_sets=progress.target_sets,
                    sets_completed=progress.sets_completed,
                    completed_reps=progress.reps_per_set,
                    target_reps=progress.reps_per_set,
                )
            ]

        if response.set_completed:

            self.reset()

            return [
                CoachEvent(
                    event_type=CoachEventType.SET_COMPLETED,
                    session_id=response.session_id,
                    set_id=response.set_id,
                    exercise_slug=progress.exercise_slug,
                    set_number=progress.sets_completed,
                    target_sets=progress.target_sets,
                    sets_completed=progress.sets_completed,
                    completed_reps=progress.reps_per_set,
                    target_reps=progress.reps_per_set,
                )
            ]

        if progress.current_set_number is None:

            return []

        event_context = {
            "session_id": response.session_id,
            "set_id": response.set_id,
            "exercise_slug": progress.exercise_slug,
            "set_number": progress.current_set_number,
            "target_sets": progress.target_sets,
            "sets_completed": progress.sets_completed,
            "completed_reps": progress.current_set_reps,
            "target_reps": progress.reps_per_set,
        }

        if not response.result.pose_detected:

            if self._missing_pose:

                return []

            self._missing_pose = True

            return [
                CoachEvent(
                    event_type=(
                        CoachEventType.NO_POSE_DETECTED
                    ),
                    **event_context,
                )
            ]

        self._missing_pose = False

        events = []

        for issue in response.result.form_events:

            try:

                issue_code = FormIssueCode(issue.code)

            except ValueError:

                continue

            events.append(
                CoachEvent(
                    event_type=CoachEventType.FORM_ISSUE,
                    issue_code=issue_code,
                    **event_context,
                )
            )

        return events