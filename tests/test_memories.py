import pytest

from tools.errors import ValidationError
from tools.notion.memories import find_relevant, save_memory


def test_save_creates_with_icon(table, notion):
    outcome, record = save_memory(table("memories"), name="Won the hackathon", type="Milestone",
                                  summary="First place at a campus hackathon with a study tool.",
                                  why="Shows shipping under time pressure.", group="Hackathon",
                                  when="2026-03-01")
    assert outcome == "created"
    page = notion.pages[record.id]
    assert page["icon"]["emoji"]


def test_same_name_updates_instead_of_duplicating(table, notion):
    save_memory(table("memories"), name="Chose CS major", type="Decision", summary="Declared CS.", why="Direction.")
    outcome, _ = save_memory(table("memories"), name="Chose CS major", type="Decision",
                             summary="Declared CS with a minor in writing.", why="Direction.")
    assert outcome == "updated"
    assert len(table("memories").all()) == 1


def test_similar_memory_in_same_group_is_updated(table):
    save_memory(table("memories"), name="Lab offer", type="Milestone", group="Research",
                summary="Received an offer to join the robotics lab this summer.", why="First lab role.")
    outcome, _ = save_memory(table("memories"), name="Robotics lab offer accepted", type="Milestone",
                             group="Research", summary="Accepted the offer to join the robotics lab this summer.",
                             why="First lab role.")
    assert outcome == "updated"
    assert len(table("memories").all()) == 1


def test_repeat_save_is_unchanged(table, notion):
    args = dict(name="Lesson on deadlines", type="Lesson", summary="Start essays a week early.", why="Avoid rush.")
    save_memory(table("memories"), **args)
    writes = len(notion.writes)
    outcome, _ = save_memory(table("memories"), **args)
    assert outcome == "unchanged" and len(notion.writes) == writes


def test_type_must_be_approved(table):
    with pytest.raises(ValidationError):
        save_memory(table("memories"), name="x", type="Area", summary="y", why="z")


def test_find_relevant(table):
    save_memory(table("memories"), name="Robotics lab", type="Work", summary="Built a robot arm controller.",
                why="Hardware experience.")
    save_memory(table("memories"), name="Poetry prize", type="Event", summary="Won a poetry prize.", why="Writing.")
    found = find_relevant(table("memories"), "robot controller")
    assert found[0].get("name") == "Robotics lab"
