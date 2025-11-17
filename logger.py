import inspect
import json
import math
from datetime import datetime

__all__ = ["log_state", "log_event"]

_FPS = 60
_MAX_SECONDS = 16
_SPRITE_SAMPLE_LIMIT = 10  # Maximum number of sprites to log per group

_frame_count = 0
_state_log_initialized = False
_event_log_initialized = False
_start_time = datetime.now()


def log_state():
    global _frame_count, _state_log_initialized

    if _frame_count > _FPS * _MAX_SECONDS:
        return

    _frame_count += 1

    now = datetime.now()

    frame = inspect.currentframe()
    if not frame:
        return

    caller = frame.f_back
    if not caller:
        return

    # 🔥 We combine LOCAL + GLOBAL + SELF attributes
    all_vars = {}

    # 1. locals
    all_vars.update(caller.f_locals)

    # 2. globals
    all_vars.update(caller.f_globals)

    # 3. attributes of `self`
    if "self" in caller.f_locals:
        try:
            self_obj = caller.f_locals["self"]
            all_vars.update(vars(self_obj))
        except:
            pass

    # STORAGE
    screen_size = []
    game_state = {}

    # --- DETECT SCREEN ---
    for val in all_vars.values():
        if hasattr(val, "get_size"):  # pygame.Surface or window
            try:
                screen_size = val.get_size()
                break
            except:
                pass

    # --- DETECT SPRITE GROUPS & INDIVIDUAL SPRITES ---
    for key, val in all_vars.items():

        # sprite groups
        if hasattr(val, "__class__") and "Group" in val.__class__.__name__:
            sprites = []
            for i, sprite in enumerate(val):
                sprites.append(_extract_sprite(sprite))
                if i >= _SPRITE_SAMPLE_LIMIT:
                    break

            game_state[key] = {
                "count": len(val),
                "sprites": sprites
            }
            continue

        # single game object
        if hasattr(val, "position"):
            game_state[key] = _extract_sprite(val)

    # OUTPUT ENTRY
    entry = {
        "timestamp": now.strftime("%H:%M:%S.%f")[:-3],
        "elapsed_s": math.floor((now - _start_time).total_seconds()),
        "frame": _frame_count,
        "screen_size": screen_size,
        **game_state
    }

    mode = "w" if not _state_log_initialized else "a"
    with open("game_state.jsonl", mode) as f:
        f.write(json.dumps(entry) + "\n")

    _state_log_initialized = True


def _extract_sprite(sprite):
    info = {"type": sprite.__class__.__name__}

    if hasattr(sprite, "position"):
        info["pos"] = [round(sprite.position.x, 2),
                       round(sprite.position.y, 2)]

    if hasattr(sprite, "velocity"):
        info["vel"] = [round(sprite.velocity.x, 2),
                       round(sprite.velocity.y, 2)]

    if hasattr(sprite, "radius"):
        info["rad"] = sprite.radius

    if hasattr(sprite, "rotation"):
        info["rot"] = round(sprite.rotation, 2)

    return info



def log_event(event_type, **details):
    global _event_log_initialized

    now = datetime.now()

    event = {
        "timestamp": now.strftime("%H:%M:%S.%f")[:-3],
        "elapsed_s": math.floor((now - _start_time).total_seconds()),
        "frame": _frame_count,
        "type": event_type,
        **details,
    }

    mode = "w" if not _event_log_initialized else "a"
    with open("game_events.jsonl", mode) as f:
        f.write(json.dumps(event) + "\n")

    _event_log_initialized = True

