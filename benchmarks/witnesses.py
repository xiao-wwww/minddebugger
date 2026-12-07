import itertools
import json
from backend.engine import admit
from backend.program import POOLS, SCOPES


def matrix():
    return {
        scope: {
            f"{a}/{b}": [
                f
                for f in POOLS[scope]
                if admit(f)["predictions"][a] != admit(f)["predictions"][b]
            ]
            for a, b in itertools.combinations(models, 2)
        }
        for scope, models in SCOPES.items()
    }


if __name__ == "__main__":
    print(json.dumps(matrix(), indent=2))
