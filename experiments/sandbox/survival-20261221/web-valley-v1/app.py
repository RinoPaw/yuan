"""Yuan Valley. Browser simulates time, Python independently replays each update."""
from pathlib import Path
import math
from flask import Flask, request, send_file

app = Flask(__name__, static_folder=None)
app.config['MAX_CONTENT_LENGTH'] = 3 * 1024**2
N = 10


def vector(seq, length):
    if type(seq) is not list or len(seq) != length or not all(
        type(v) in (int, float) and math.isfinite(v) and abs(v) <= 10000 for v in seq
    ):
        raise ValueError('输入维度或数值异常')
    return seq


def features(row):
    energy, eat, tone, size, distance, old, shelter = vector(row, 7)
    return [1, eat, tone, size, distance, old, shelter,
            energy * eat, tone * size, energy * shelter]


def dot(left, right):
    return math.fsum(x * y for x, y in zip(left, right, strict=True))


class Yuan:
    """Shared Gaussian regression. Identity prior, unit observation variance."""
    def __init__(self):
        self.mu = [0.] * N
        self.P = [[float(i == j) for j in range(N)] for i in range(N)]

    def sample(self, z):
        L = [[0.] * N for _ in range(N)]
        for i, row in enumerate(self.P):
            for j in range(i+1):
                val = row[j] - dot(L[i], L[j])
                L[i][j] = math.sqrt(val) if i == j else val / L[j][j]
        return [v + dot(r, z) for r, v in zip(L, self.mu)]

    def update(self, x, y):
        v = [dot(row, x) for row in self.P]
        den = 1 + dot(v, x)
        error = y - dot(self.mu, x)
        for j in range(N):
            self.mu[j] += v[j] / den * error
            for i in range(N):
                self.P[j][i] -= v[j] * v[i] / den
        return dot(self.mu, x)


def verify(rows):
    if type(rows) is not list or len(rows) > 3000:
        raise ValueError('记录数异常')
    learner = Yuan()
    worst = 0.
    for n, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or type(row['x']) is not list or not 1 <= len(row['x']) <= 64:
            raise ValueError('候选数量异常')
        vectors = list(map(features, row['x']))
        z = vector(row['z'], N)
        chosen_scores = vector(row['p'], len(vectors))
        y, post = vector([row['y'], row['after']], 2)
        if abs(y) > 12:
            raise ValueError('体力变化越界')
        weights = learner.sample(z)
        scores = [dot(weights, x) for x in vectors]
        prediction = learner.update(vectors[0], y)
        gaps = [abs(x - p) for x, p in zip(scores, chosen_scores)]
        worst = max(worst, *gaps, abs(prediction-post), max(scores)-scores[0])
        if worst > 1e-7:
            raise ValueError(f'第 {n} 次评分、选择或更新不一致')
    return {'n': len(rows), 'max_error': worst, 'mu': learner.mu}


@app.get('/')
def index():
    return send_file(Path(__file__).with_name('Yuan-Valley.html'))


@app.post('/verify')
def verify_endpoint():
    try:
        return verify(request.get_json(silent=True))
    except (KeyError, TypeError, OverflowError, ZeroDivisionError):
        return {'error': '记录结构不正确'}, 400
    except ValueError as exc:
        return {'error': str(exc)}, 400


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5127, debug=False)

