from owlix.commands.core import (cp_command, mv_command, explorer_command, mkdir_command, cd_command,
                                 rm_command, touch_command, tree_command, ls_command)
from owlix.commands.view_edit import (head_command, tail_command, less_command, cat_command, nano_command,
                                 cut_command, uniq_command, wc_command, echo_command, diff_command, sort_command)
from owlix.shell.history import create_history_handler
from owlix.commands.owlix import owlix_command, owlix_config_command
from owlix.commands.system import chmod_command, whoami_command, uname_command
from owlix.shell.external import execute_external_command

COMMAND_REGISTRY = {}


def register_command(name, handler):
    """Register or replace a command handler."""
    if not callable(handler):
        raise TypeError("Command handler must be callable.")
    COMMAND_REGISTRY[name] = handler


def unregister_command(name):
    """Remove a command. Returns its handler, or None."""
    return COMMAND_REGISTRY.pop(name, None)


def get_command(name):
    return COMMAND_REGISTRY.get(name)


def command_exists(name):
    return name in COMMAND_REGISTRY


def list_commands():
    return sorted(COMMAND_REGISTRY)


def load_builtin_commands():
    """Register built-in commands provided by OWLIX."""
    register_command("cp", cp_command)
    register_command("mv", mv_command)
    register_command("rm", rm_command)
    register_command("explorer", explorer_command)
    register_command("cd", cd_command)
    register_command("mkdir", mkdir_command)
    register_command("touch", touch_command)
    register_command("ls", ls_command)
    register_command("tree", tree_command)

    # view & editing commands
    register_command("cat", cat_command)
    register_command("less", less_command)
    register_command("head", head_command)
    register_command("nano", nano_command)
    register_command("cut", cut_command)
    register_command("uniq", uniq_command)
    register_command("echo", echo_command)
    register_command("wc", wc_command)
    register_command("sort", sort_command)
    register_command("diff", diff_command)

    # permission & info

    register_command("history", create_history_handler)
    register_command("chmod", chmod_command)
    register_command("whoami", whoami_command)
    register_command("uname", uname_command)

    # Owlix commands
    register_command("owlix config", owlix_config_command)
    register_command("owlix", owlix_command)






    
    

    register_command("help", help_command)

def help_command(arguments):
    if arguments:
        name = arguments[0]
        handler = get_command(name)
        if handler is None:
            print(f"help: unknown command '{name}'")
        else:
            print(handler.__doc__ or f"No help available for '{name}'...")
        return

    print("Available commands:")
    for name in list_commands():
        print(f"  {name}")
    print("\nUse '<command> --help' for command-specific help.")
