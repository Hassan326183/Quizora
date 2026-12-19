
from test_workflow import app
from adapters.csv_adapter import CSVResultAdapter
from types import SimpleNamespace
from datetime import datetime
from decimal import Decimal
import csv
import io


# Test 1 - CSV Adapter Conversion

def test_csv_adapter():

    result = SimpleNamespace(
        score=Decimal('8.00'),
        total_marks=Decimal('10.00'),
        percentage=Decimal('80.00')
    )

    attempt = SimpleNamespace(
        submitted_at=datetime(2026, 12, 19, 10, 30)
    )

    student = SimpleNamespace(
        user_id=1,
        name='Youssef Hany',
        email='student@quizora.test'
    )

    results = [(result, attempt, student)]

    output = CSVResultAdapter.adapt(results)

    rows = list(csv.reader(io.StringIO(output)))

    assert len(rows) == 2

    assert rows[0] == [
        'Student ID',
        'Student Name',
        'Email',
        'Score',
        'Total Marks',
        'Percentage',
        'Submitted At (UTC)'
    ]

    assert rows[1] == [
        '1',
        'Youssef Hany',
        'student@quizora.test',
        '8.00',
        '10.00',
        '80.00',
        '2026-12-19T10:30:00'
    ]


# Test 2 - CSV Security

def test_csv_security():

    unsafe_values = [
        '=1+1',
        '+123',
        '-123',
        '@SUM(A1)',
        '  =1+1',
        '\t123',
        '\r123',
        '\n123'
    ]

    for value in unsafe_values:

        safe = CSVResultAdapter.safe_csv_text(value)

        assert safe == "'" + value

    assert CSVResultAdapter.safe_csv_text(
        'Youssef Hany'
    ) == 'Youssef Hany'

    assert CSVResultAdapter.safe_csv_text(
        'student@quizora.test'
    ) == 'student@quizora.test'
