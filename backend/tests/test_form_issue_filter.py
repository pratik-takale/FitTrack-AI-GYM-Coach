
from app.processing.form_issue_filter import FormIssueFilter


ISSUE = "HIP_BELOW_BODY_LINE"


def test_single_frame_ignored():

    issue_filter = FormIssueFilter()

    confirmed, events = issue_filter.update(
        [ISSUE],
        0,
    )

    assert confirmed == []
    assert events == []


def test_persistent_issue():

    issue_filter = FormIssueFilter()

    issue_filter.update([ISSUE], 0)

    issue_filter.update([ISSUE], 150)

    confirmed, events = issue_filter.update(
        [ISSUE],
        350,
    )

    assert confirmed == [ISSUE]
    assert len(events) == 1
    assert events[0].code == ISSUE
    assert events[0].duration_ms == 350


def test_feedback_cooldown():

    issue_filter = FormIssueFilter()

    issue_filter.update([ISSUE], 0)

    issue_filter.update([ISSUE], 150)

    issue_filter.update([ISSUE], 350)

    confirmed, events = issue_filter.update(
        [ISSUE],
        500,
    )

    assert confirmed == [ISSUE]

    assert events == []


def test_issue_disappears():

    issue_filter = FormIssueFilter()

    issue_filter.update([ISSUE], 0)

    issue_filter.update([ISSUE], 150)

    issue_filter.update([], 200)

    confirmed, events = issue_filter.update(
        [ISSUE],
        400,
    )

    assert confirmed == []
    assert events == []


def test_ineligible_tracking():

    issue_filter = FormIssueFilter()

    issue_filter.update([ISSUE], 0)

    issue_filter.update([ISSUE], 150)

    confirmed, events = issue_filter.update(
        [ISSUE],
        400,
        eligible=False,
    )

    assert confirmed == []
    assert events == []


def test_tracking_error_not_form_issue():

    issue_filter = FormIssueFilter()

    for timestamp in [0, 150, 350]:

        confirmed, events = issue_filter.update(
            ["LOW_LANDMARK_CONFIDENCE"],
            timestamp,
        )

    assert confirmed == []
    assert events == []


def test_frame_gap_resets_persistence():

    issue_filter = FormIssueFilter()

    issue_filter.update([ISSUE], 0)

    issue_filter.update([ISSUE], 150)

    confirmed, events = issue_filter.update(
        [ISSUE],
        1000,
    )

    assert confirmed == []
    assert events == []


def test_cooldown_expiration():

    issue_filter = FormIssueFilter()

    for timestamp in [0, 150, 350]:

        issue_filter.update(
            [ISSUE],
            timestamp,
        )

    issue_filter.update([], 500)

    for timestamp in [6000, 6200, 6400]:

        confirmed, events = issue_filter.update(
            [ISSUE],
            timestamp,
        )

    assert confirmed == [ISSUE]
    assert len(events) == 1
