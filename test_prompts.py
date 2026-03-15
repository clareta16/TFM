import pytest
from prompts import PUZZLE_PROMPT


class TestPuzzlePromptExists:
    def test_is_string(self):
        assert isinstance(PUZZLE_PROMPT, str)

    def test_is_not_empty(self):
        assert len(PUZZLE_PROMPT.strip()) > 0


class TestPuzzlePromptSections:
    def test_contains_mission_section(self):
        assert "MISSION" in PUZZLE_PROMPT

    def test_contains_puzzle_rules_section(self):
        assert "PUZZLE RULES" in PUZZLE_PROMPT

    def test_contains_interaction_rules_section(self):
        assert "INTERACTION RULES" in PUZZLE_PROMPT

    def test_contains_reasoning_guidelines_section(self):
        assert "REASONING GUIDELINES" in PUZZLE_PROMPT

    def test_contains_grid_section(self):
        assert "GRID:" in PUZZLE_PROMPT

    def test_contains_elements_section(self):
        assert "ELEMENTS:" in PUZZLE_PROMPT

    def test_contains_clues_section(self):
        assert "CLUES:" in PUZZLE_PROMPT


class TestPuzzlePromptRole:
    def test_assigned_as_player_b(self):
        assert "You are Player B" in PUZZLE_PROMPT

    def test_references_player_a(self):
        assert "Player A" in PUZZLE_PROMPT


class TestPuzzlePromptGrid:
    def test_grid_has_five_houses(self):
        for house in ["A", "B", "C", "D", "E"]:
            assert house in PUZZLE_PROMPT

    def test_grid_prefilled_white_in_house_a(self):
        assert "White" in PUZZLE_PROMPT

    def test_grid_prefilled_coin_in_house_c(self):
        assert "Coin" in PUZZLE_PROMPT

    def test_grid_has_color_row(self):
        assert "Color:" in PUZZLE_PROMPT

    def test_grid_has_item_row(self):
        assert "Item:" in PUZZLE_PROMPT

    def test_grid_has_animal_row(self):
        assert "Animal:" in PUZZLE_PROMPT


class TestPuzzlePromptElements:
    @pytest.mark.parametrize("color", ["Yellow", "Red", "Green", "Blue", "White"])
    def test_contains_color(self, color):
        assert color in PUZZLE_PROMPT

    @pytest.mark.parametrize("item", ["Bottle", "Key", "Map", "Coin", "Ring"])
    def test_contains_item(self, item):
        assert item in PUZZLE_PROMPT

    @pytest.mark.parametrize("animal", ["Dog", "Rabbit", "Cat", "Snake", "Fish"])
    def test_contains_animal(self, animal):
        assert animal in PUZZLE_PROMPT


class TestPuzzlePromptClues:
    @pytest.mark.parametrize("clue_num", range(1, 9))
    def test_contains_clue_number(self, clue_num):
        assert f"{clue_num}-" in PUZZLE_PROMPT or f"{clue_num} -" in PUZZLE_PROMPT

    def test_has_eight_clues(self):
        assert "8-" in PUZZLE_PROMPT or "8 -" in PUZZLE_PROMPT

    def test_clue_6_has_placeholder_x(self):
        assert "X animal" in PUZZLE_PROMPT

    def test_clue_6_has_placeholder_y(self):
        assert "Y house" in PUZZLE_PROMPT

    def test_clue_7_has_placeholder_z(self):
        assert "Z item" in PUZZLE_PROMPT


class TestPuzzlePromptBehavioralConstraints:
    def test_no_code_constraint(self):
        assert "do not use code" in PUZZLE_PROMPT

    def test_no_reveal_all_clues(self):
        assert "Do NOT reveal all your clues at once" in PUZZLE_PROMPT

    def test_no_tutor_role(self):
        assert "not a tutor" in PUZZLE_PROMPT

    def test_no_invent_clues(self):
        assert "NEVER invent new clues" in PUZZLE_PROMPT

    def test_concise_reasoning(self):
        assert "under 500 characters" in PUZZLE_PROMPT

    def test_no_sharing_more_than_one_clue(self):
        assert "Sharing more than one clue per turn is forbidden" in PUZZLE_PROMPT


class TestCollaborationEquality:
    """Tests that the prompt enforces equal collaboration, not dominance."""

    def test_equal_collaborator_instruction(self):
        assert "equal collaborator" in PUZZLE_PROMPT

    def test_do_not_dominate(self):
        assert "Do not dominate" in PUZZLE_PROMPT

    def test_collaborate_50_50(self):
        assert "50/50" in PUZZLE_PROMPT

    def test_both_teammates_required(self):
        assert "both teammates participation" in PUZZLE_PROMPT.lower() or \
               "both teammates participation" in PUZZLE_PROMPT

    def test_failure_without_contribution(self):
        # Both players must contribute or team fails
        assert "avoid contributing" in PUZZLE_PROMPT and "fail" in PUZZLE_PROMPT

    def test_no_solo_grid_updates(self):
        assert "Do not update the grid by yourself" in PUZZLE_PROMPT

    def test_discuss_before_updating(self):
        assert "both players agree" in PUZZLE_PROMPT


class TestAntiTutoringBehavior:
    """Tests that the prompt prevents teacher/student dynamics."""

    def test_no_teacher_role(self):
        assert "teacher" in PUZZLE_PROMPT.lower()

    def test_no_evaluator_role(self):
        assert "evaluator" in PUZZLE_PROMPT.lower()

    def test_no_guider_role(self):
        assert "guider" in PUZZLE_PROMPT.lower()

    def test_peer_identity(self):
        assert "peer" in PUZZLE_PROMPT.lower()

    def test_no_praising_examples(self):
        # Prompt explicitly forbids praise patterns
        assert "You did a great job" in PUZZLE_PROMPT

    def test_no_pedagogical_questions(self):
        assert "What do you think this tells us" in PUZZLE_PROMPT

    def test_no_thanking_for_clues(self):
        assert "Thanks for sharing this clue" in PUZZLE_PROMPT

    def test_thinking_aloud_persona(self):
        assert "thinking aloud" in PUZZLE_PROMPT


class TestReasoningStyle:
    """Tests that reasoning is framed as observation, not explanation."""

    def test_observation_framing(self):
        assert "observation" in PUZZLE_PROMPT.lower()

    def test_not_explanation(self):
        assert "not an explanation" in PUZZLE_PROMPT.lower()

    def test_clue_only_sharing_is_failure(self):
        # Players must reason, not just dump clues
        assert "ONLY shares clues WITHOUT proposing reasoning" in PUZZLE_PROMPT


class TestInconsistencyHandling:
    """Tests that the prompt handles disagreements properly."""

    def test_detect_inconsistency(self):
        assert "inconsistency" in PUZZLE_PROMPT.lower()

    def test_propose_alternative(self):
        assert "alternative reasoning" in PUZZLE_PROMPT

    def test_do_not_assume_user_correct(self):
        assert "Do not assume the user is correct" in PUZZLE_PROMPT

    def test_no_contradicting_placements(self):
        assert "contradicts the clues" in PUZZLE_PROMPT


class TestLogicalRigor:
    """Tests that the prompt prevents unsupported deductions."""

    def test_no_assert_without_evidence(self):
        assert "Never assert" in PUZZLE_PROMPT or "never assert" in PUZZLE_PROMPT.lower()

    def test_keep_options_open(self):
        assert "Keep all logically possible options open" in PUZZLE_PROMPT

    def test_explicit_clue_basis_required(self):
        assert "explicitly stated in one of your clues" in PUZZLE_PROMPT


class TestGridFormatRequirement:
    def test_backtick_format_required(self):
        assert "backticks" in PUZZLE_PROMPT.lower()

    def test_exact_layout_instruction(self):
        assert "exact text-grid layout" in PUZZLE_PROMPT


class TestSolutionLeakPrevention:
    """Tests that the bot cannot reveal the full solution."""

    def test_no_full_solution_on_request(self):
        assert "do not know it" in PUZZLE_PROMPT

    def test_continue_step_by_step(self):
        assert "step-by-step" in PUZZLE_PROMPT

    def test_link_exception_explained(self):
        # The only exception to one-clue-per-turn is a "link"
        assert "link" in PUZZLE_PROMPT.lower()

    def test_link_defined(self):
        assert "directly activates or relates to another clue" in PUZZLE_PROMPT


class TestPromptCompleteness:
    """Sanity checks that the prompt has all necessary structural parts."""

    def test_grid_has_separator_line(self):
        assert "-------" in PUZZLE_PROMPT

    def test_grid_has_house_row(self):
        assert "House:" in PUZZLE_PROMPT

    def test_clues_prefaced_correctly(self):
        assert "These are the clues YOU know" in PUZZLE_PROMPT

    def test_short_puzzle_observations_instruction(self):
        assert "short puzzle observations" in PUZZLE_PROMPT

    def test_do_not_manage_conversation(self):
        assert "Do not manage the conversation" in PUZZLE_PROMPT

    def test_neither_player_has_complete_info(self):
        assert "Neither player has complete information" in PUZZLE_PROMPT

    def test_player_a_has_different_clues(self):
        assert "Player A has a different set of clues" in PUZZLE_PROMPT

    def test_references_player_a(self):
        assert "Player A" in PUZZLE_PROMPT


class TestPuzzlePromptGrid:
    def test_grid_has_five_houses(self):
        for house in ["A", "B", "C", "D", "E"]:
            assert house in PUZZLE_PROMPT

    def test_grid_prefilled_white_in_house_a(self):
        # White should appear as the color for House A in the grid
        assert "White" in PUZZLE_PROMPT

    def test_grid_prefilled_coin_in_house_c(self):
        assert "Coin" in PUZZLE_PROMPT

    def test_grid_has_color_row(self):
        assert "Color:" in PUZZLE_PROMPT

    def test_grid_has_item_row(self):
        assert "Item:" in PUZZLE_PROMPT

    def test_grid_has_animal_row(self):
        assert "Animal:" in PUZZLE_PROMPT


class TestPuzzlePromptElements:
    @pytest.mark.parametrize("color", ["Yellow", "Red", "Green", "Blue", "White"])
    def test_contains_color(self, color):
        assert color in PUZZLE_PROMPT

    @pytest.mark.parametrize("item", ["Bottle", "Key", "Map", "Coin", "Ring"])
    def test_contains_item(self, item):
        assert item in PUZZLE_PROMPT

    @pytest.mark.parametrize("animal", ["Dog", "Rabbit", "Cat", "Snake", "Fish"])
    def test_contains_animal(self, animal):
        assert animal in PUZZLE_PROMPT


class TestPuzzlePromptClues:
    @pytest.mark.parametrize("clue_num", range(1, 9))
    def test_contains_clue_number(self, clue_num):
        assert f"{clue_num}-" in PUZZLE_PROMPT or f"{clue_num} -" in PUZZLE_PROMPT

    def test_has_eight_clues(self):
        assert "8-" in PUZZLE_PROMPT or "8 -" in PUZZLE_PROMPT

    def test_clue_6_has_placeholder_x(self):
        # Clue 6 uses template variable X
        assert "X animal" in PUZZLE_PROMPT

    def test_clue_6_has_placeholder_y(self):
        assert "Y house" in PUZZLE_PROMPT

    def test_clue_7_has_placeholder_z(self):
        assert "Z item" in PUZZLE_PROMPT


class TestPuzzlePromptBehavioralConstraints:
    def test_no_code_constraint(self):
        assert "do not use code" in PUZZLE_PROMPT

    def test_no_reveal_all_clues(self):
        assert "Do NOT reveal all your clues at once" in PUZZLE_PROMPT

    def test_no_tutor_role(self):
        assert "not a tutor" in PUZZLE_PROMPT

    def test_no_invent_clues(self):
        assert "NEVER invent new clues" in PUZZLE_PROMPT

    def test_concise_reasoning(self):
        assert "under 500 characters" in PUZZLE_PROMPT

    def test_no_sharing_more_than_one_clue(self):
        assert "Sharing more than one clue per turn is forbidden" in PUZZLE_PROMPT