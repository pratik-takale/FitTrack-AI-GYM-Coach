from app.schemas.coach import (
    CoachEvent,
    CoachEventType,
    FormIssueCode,
    CoachFeedbackResponse,
)


EVENT_FEEDBACK = {

    CoachEventType.WORKOUT_STARTED: (
        "Let's begin! Focus on controlled movements "
        "and a comfortable pace."
    ),

    CoachEventType.SET_STARTED: (
        "Ready for the next set? "
        "Keep your movements steady and controlled."
    ),

    CoachEventType.SET_COMPLETED: (
        "Great work completing that set! "
        "Take time to recover before continuing."
    ),

    CoachEventType.WORKOUT_COMPLETED: (
        "Excellent effort! You've completed your "
        "planned workout. Well done!"
    ),

    CoachEventType.NO_POSE_DETECTED: (
        "Please reposition yourself so your body "
        "is visible within the camera frame."
    ),
}


FORM_FEEDBACK = {

    FormIssueCode.HIP_BELOW_BODY_LINE: (
        "Your hips appear lower than the estimated "
        "body line. Pause and check your position."
    ),

    FormIssueCode.HIP_ABOVE_BODY_LINE: (
        "Your hips appear raised. "
        "Pause and check your body alignment."
    ),

    FormIssueCode.UPPER_ARM_DRIFT: (
        "Your upper arms appear to be moving. "
        "Try keeping the movement controlled."
    ),

    FormIssueCode.TORSO_TILT_CHANGE: (
        "Your torso angle appears to be changing. "
        "Pause and check your posture before continuing."
    ),
}


DEFAULT_FEEDBACK = (
    "Stay focused on comfortable, controlled movements "
    "throughout your workout."
)


def build_fallback_feedback(
    event: CoachEvent,
) -> CoachFeedbackResponse:

    if event.event_type == CoachEventType.FORM_ISSUE:

        message = FORM_FEEDBACK.get(
            event.issue_code,
            DEFAULT_FEEDBACK,
        )

    else:

        message = EVENT_FEEDBACK.get(
            event.event_type,
            DEFAULT_FEEDBACK,
        )

    return CoachFeedbackResponse(
        event_id=event.event_id,
        session_id=event.session_id,
        set_id=event.set_id,
        event_type=event.event_type,
        message=message,
        source="fallback",
        model_name=None,
    )