"""1Password as the only password manager, also for command line tools"""
from helpers import by_hand, expect, output, run

AUTOFILL = "com.1password.1password.autofill-extension"
PROVIDERS = "com.apple.authentication-services-credential-provider-ui"


def up(mac):
    run("pluginkit", "-e", "use", "-i", AUTOFILL)
    if not signed_in():
        by_hand("sign in to 1Password, then Settings > Developer, turn on Integrate with 1Password CLI and MCP clients")
    by_hand("System Settings > General > AutoFill & Passwords, turn off Passwords and set up codes in 1Password")


def down(mac):
    run("pluginkit", "-e", "ignore", "-i", AUTOFILL)


def check(mac):
    expect("1Password fills in passwords", output("pluginkit", "-m", "-p", PROVIDERS).startswith("+"))
    expect("1Password works in the terminal", signed_in())


def signed_in():
    """Lists the accounts without asking anyone to unlock them."""
    return bool(output("op", "account", "list"))
