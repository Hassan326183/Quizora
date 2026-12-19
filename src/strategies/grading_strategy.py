from abc import ABC, abstractmethod

class GradingStrategy(ABC):
    @abstractmethod
    def is_correct(self, question, answer):
        pass

class MultipleChoiceStrategy(GradingStrategy):
    def is_correct(self, question, answer):
        option = answer.selected_option if answer else None
        return bool(option and option.question_id == question.question_id and option.is_correct)

class TrueFalseStrategy(GradingStrategy):
    def is_correct(self, question, answer):
        option = answer.selected_option if answer else None
        return bool(option and option.question_id == question.question_id and option.is_correct)

STRATEGIES = {'MCQ': MultipleChoiceStrategy(), 'TF': TrueFalseStrategy()}

def get_strategy(question_type):
    return STRATEGIES[question_type]
