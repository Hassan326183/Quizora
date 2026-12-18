
import csv
import io


# PHASE 5 Youssef - Adapter Pattern

class CSVResultAdapter:

    HEADERS = [
        'Student ID',
        'Student Name',
        'Email',
        'Score',
        'Total Marks',
        'Percentage',
        'Submitted At (UTC)'
    ]

    @staticmethod
    def safe_csv_text(value):

        value = str(value)

        if (
            value.lstrip().startswith(('=', '+', '-', '@'))
            or value.startswith(('\t', '\r', '\n'))
        ):
            return "'" + value

        return value

    @classmethod
    def adapt(cls, results):

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(cls.HEADERS)

        for result, attempt, student in results:

            writer.writerow([
                student.user_id,
                cls.safe_csv_text(student.name),
                cls.safe_csv_text(student.email),
                result.score,
                result.total_marks,
                result.percentage,
                attempt.submitted_at.isoformat()
                if attempt.submitted_at else ''
            ])

        return output.getvalue()
