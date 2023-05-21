# import pandas as pd

# from website.nlp import ktrain_postprocess

# CONTEXT = (
#     "Deep learning is a subset of machine learning, which is essentially a neural network with three or more layers."
# )
# QUESTION = "What is deep learning?"


# def test_ktrain_postprocess_empty_answers():
#     answers = []
#     result = ktrain_postprocess(answers)
#     assert result[1] == "<div><font color='red'> No answer found </font></div>"


# def test_ktrain_postprocess_with_answers():
#     answers = [
#         {
#             "answer": "Answer 1",
#             "sentence_beginning": "Sentence beginning 1",
#             "sentence_end": "Sentence end 1",
#             "confidence": 0.9,
#             "reference": "Key 1\thttp://www.reference1.com",
#         },
#         {
#             "answer": "Answer 2",
#             "sentence_beginning": "Sentence beginning 2",
#             "sentence_end": "Sentence end 2",
#             "confidence": 0.8,
#             "reference": "Key 2\thttp://www.reference2.com",
#         },
#     ]
#     expected_df = pd.DataFrame(
#         [
#             [
#                 "Answer 1",
#                 "<div>Sentence beginning 1 <font color='green'>Answer 1</font> Sentence end 1</div>",
#                 0.9,
#             ],
#             [
#                 "Answer 2",
#                 "<div>Sentence beginning 2 <font color='green'>Answer 2</font> Sentence end 2</div>",
#                 0.8,
#             ],
#         ],
#         columns=["Candidate Answer", "Context", "Conf."],
#     )
#     result_df, results_html = ktrain_postprocess(answers)
#     assert expected_df.equals(result_df)
#     results_html is not None


# def test_q_and_a_ktrain():
#     answer_request = AnswerRequest(text_input=CONTEXT, question_input=QUESTION)
#     result = q_and_a_ktrain(answer_request)
#     assert len(result) > 0
