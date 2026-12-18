"""Answer every maze found in the single file under /input.

Blocks separated by a blank line are independent mazes.  For each one the
program writes the number of steps from S to E (or -1 when E cannot be
reached) to the matching .out file under /output, one answer per line.

The search expands from both ends at once, always growing whichever
frontier is currently smaller.  A one-cell wall frame is added around the
maze first, so neighbour positions are plain index arithmetic on a flat
list with no edge tests.  That single list encodes everything:

    1        wall
    0        open cell nobody has reached yet
    v >= 2   reached from S in v - 2 steps
    v <= -2  reached from E in -v - 2 steps

When an expansion touches cells owned by the other side, the rest of the
layer is still scanned before answering, because a later cell in the same
layer may give a shorter meeting point.
"""

from pathlib import Path

WALL = "#"
_WALL_BYTES = WALL.encode()
# bytes.translate() lookup turning a padded board into the initial marks
# list in one C-level pass: wall bytes become 1, everything else 0.
_INITIAL_MARKS = bytes(1 if code == ord(WALL) else 0 for code in range(256))


class _MazeSearch:
    """Bidirectional breadth-first search over one padded maze."""

    __slots__ = ("marks", "row_step", "frontiers", "depths")

    def __init__(self, lines):
        inner_width = max(len(line) for line in lines)
        self.row_step = inner_width + 2
        fence = _WALL_BYTES * self.row_step
        parts = [fence]
        for line in lines:
            # Short rows are filled out with wall on the right.
            parts.append(
                _WALL_BYTES + line.ljust(inner_width, _WALL_BYTES) + _WALL_BYTES
            )
        parts.append(fence)
        board = b"".join(parts)

        self.marks = list(board.translate(_INITIAL_MARKS))
        origin = board.index(b"S")
        target = board.index(b"E")
        self.marks[origin] = 2
        self.marks[target] = -2
        # Side 0 grows out of S, side 1 grows out of E.
        self.frontiers = [[origin], [target]]
        self.depths = [0, 0]

    def run(self):
        while self.frontiers[0] and self.frontiers[1]:
            side = 0 if len(self.frontiers[0]) <= len(self.frontiers[1]) else 1
            meeting = self._advance(side)
            if meeting is not None:
                return meeting
        return -1

    def _advance(self, side):
        """Grow one frontier by a single layer.

        Returns the shortest S-E distance if this layer meets the other
        side, otherwise None.  The whole layer is always processed so the
        minimum over all meeting cells is found.
        """
        marks = self.marks
        step = self.row_step
        next_depth = self.depths[side] + 1
        upcoming = []
        push = upcoming.append
        best = None

        if side == 0:
            stamp = next_depth + 2
            for position in self.frontiers[0]:
                neighbour = position - 1
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value < 0:
                    candidate = next_depth - value - 2
                    if best is None or candidate < best:
                        best = candidate
                neighbour = position + 1
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value < 0:
                    candidate = next_depth - value - 2
                    if best is None or candidate < best:
                        best = candidate
                neighbour = position - step
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value < 0:
                    candidate = next_depth - value - 2
                    if best is None or candidate < best:
                        best = candidate
                neighbour = position + step
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value < 0:
                    candidate = next_depth - value - 2
                    if best is None or candidate < best:
                        best = candidate
        else:
            stamp = -(next_depth + 2)
            for position in self.frontiers[1]:
                neighbour = position - 1
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value > 1:
                    candidate = next_depth + value - 2
                    if best is None or candidate < best:
                        best = candidate
                neighbour = position + 1
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value > 1:
                    candidate = next_depth + value - 2
                    if best is None or candidate < best:
                        best = candidate
                neighbour = position - step
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value > 1:
                    candidate = next_depth + value - 2
                    if best is None or candidate < best:
                        best = candidate
                neighbour = position + step
                value = marks[neighbour]
                if value == 0:
                    marks[neighbour] = stamp
                    push(neighbour)
                elif value > 1:
                    candidate = next_depth + value - 2
                    if best is None or candidate < best:
                        best = candidate

        self.frontiers[side] = upcoming
        self.depths[side] = next_depth
        return best


def _answers_for(payload):
    text = payload.replace(b"\r\n", b"\n").strip(b"\n")
    if not text:
        return []
    return [
        str(_MazeSearch(block.split(b"\n")).run())
        for block in text.split(b"\n\n")
    ]


def run_program():
    source = next(Path("/input").iterdir())
    answers = _answers_for(source.read_bytes())
    output_dir = Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)
        if source.name.endswith(".in"):
        output_name = source.name[:-3] + ".out"
    else:
        output_name = source.name + ".out"
    (output_dir / output_name).write_text(
        "\n".join(answers) + "\n", encoding="ascii"
    )


if __name__ == "__main__":
    run_program()
