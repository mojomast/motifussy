# Motifussy

Motif is a Python CLI for home choreography phrase practice. It translates Laban Movement Analysis concepts — Effort, Shape, Space, level, kinesphere, initiation, and recovery — into practical diagnostics for short movement phrases.

Instead of generating choreography, Motif helps dancers, drama teachers, fitness instructors, theater kids, parents, and hobby creators revise movement they already have. It flags effort monotony, level flatness, cramped reach, repeated initiation points, missing recovery after accents, and likely emotional mismatches.

## Install

```bash
git clone https://github.com/mojomast/motifussy.git
cd motifussy
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

## Quick demo

```bash
motif
```

The default command analyzes a built-in "flat living-room phrase" and prints a phrase lane, variety score, and repair prompts.

## Usage

Create a sample phrase:

```bash
motif sample --kind flat --output flat.json
motif sample --kind balanced --output balanced.csv
```

Analyze a phrase:

```bash
motif analyze flat.json
motif analyze flat.json --format json
motif analyze balanced.csv --format csv
```

Print a rehearsal card:

```bash
motif card flat.json
```

Learn the movement vocabulary:

```bash
motif explain actions
motif explain fields
motif explain feelings
```

## Phrase file format

JSON input uses this shape:

```json
{
  "title": "Flat living-room phrase",
  "intended_feeling": "open triumphant",
  "context": "dance",
  "tempo_band": "medium",
  "space_constraints": "living room",
  "beats": [
    {
      "count": "1",
      "movement": "step and point",
      "weight": "strong",
      "time": "sudden",
      "space": "direct",
      "flow": "bound",
      "level": "middle",
      "reach": "near",
      "pathway": "straight",
      "initiation": "hand",
      "shape": "directional",
      "recovery": "none"
    }
  ]
}
```

CSV input accepts the same beat fields plus optional phrase metadata columns: `title`, `intended_feeling`, `context`, `tempo_band`, and `space_constraints`.

## What Motif checks

- **Effort monotony:** too many counts share one effort action such as punch, glide, float, or wring.
- **Factor monotony:** weight, time, space, or flow stays the same for most of the phrase.
- **Level flatness:** a phrase longer than eight counts stays low, middle, or high throughout.
- **Kinesphere compression:** an expansive feeling never reaches beyond the body bubble.
- **Initiation overuse:** too many actions begin from the same body part.
- **Recovery debt:** accents, turns, drops, freezes, or sudden hits are not followed by settle, rebound, suspension, or breath.
- **Emotional mismatch:** the intended feeling and effort profile fight each other.
- **Missing stillness:** longer phrases have no pause, hold, freeze, or suspension.

## Development

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e . pytest
pytest tests/ -q
python -m motif --help
```

## Design notes

Motif is intentionally offline and deterministic. It does not use cameras, pose estimation, cloud storage, or AI choreography generation. The goal is a compact rehearsal language that lets ordinary creators say: "count 4 needs recovery," "the whole phrase is sudden/direct," or "my triumphant phrase never reaches far."
