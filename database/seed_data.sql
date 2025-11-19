-- Operation Data Detective Seed Data
-- Populate questions and final challenges
-- NOTE: Update the expected_clue values with your actual answers

-- Insert questions Q1-Q5
-- Replace 'answer1', 'answer2', etc. with your actual expected clues
INSERT INTO questions (question_number, expected_clue, hint_text) VALUES
(1, 'answer1', 'Hint for question 1'),
(2, 'answer2', 'Hint for question 2'),
(3, 'answer3', 'Hint for question 3'),
(4, 'answer4', 'Hint for question 4'),
(5, 'answer5', 'Hint for question 5')
ON CONFLICT (question_number) DO UPDATE SET
    expected_clue = EXCLUDED.expected_clue,
    hint_text = EXCLUDED.hint_text;

-- Insert final challenges (2 challenges)
-- Replace 'final1' and 'final2' with your actual expected clues
INSERT INTO final_challenges (challenge_number, expected_clue, time_window_seconds) VALUES
(1, 'final1', 300),  -- 5 minutes = 300 seconds
(2, 'final2', 300)
ON CONFLICT (challenge_number) DO UPDATE SET
    expected_clue = EXCLUDED.expected_clue,
    time_window_seconds = EXCLUDED.time_window_seconds;

