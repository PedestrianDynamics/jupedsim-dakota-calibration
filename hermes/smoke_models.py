"""Smoke test: every alternative model at defaults, v0 = 1.55, b = 2.4, seed 1. Prints time and observables."""
import pathlib, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import models, observables as obs, scenario

def one(name):
    f = pathlib.Path(f"/private/tmp/claude-503/-Users-chraibi-workspace-ped-dyn-org-studies/87c4f504-da79-451d-8153-ba6e347e98f1/scratchpad/smoke_{name}.sqlite")
    t = time.time()
    try:
        el = scenario.run_model(2.4, 1, str(f), name, {"desired_speed": 1.55})
        r = obs.compute(obs.load_simulation(str(f)), 2.4)
        return name, f"wall {time.time()-t:.0f}s sim {el:.0f}s crossed {r['n_total']} flow {r['flow']:.2f} rho {r['density']:.2f} v {r['speed']:.2f}"
    except Exception as e:
        return name, f"FAILED after {time.time()-t:.0f}s: {type(e).__name__}: {str(e)[:300]}"

if __name__ == "__main__":
    names = sys.argv[1:] or list(models.MODELS)
    with ProcessPoolExecutor(len(names)) as ex:
        for n, msg in ex.map(one, names):
            print(n, msg, flush=True)
