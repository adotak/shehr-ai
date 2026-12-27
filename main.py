"""Interactive CLI Application for the Pakistan Capitals & Heritage Guide."""

import argparse
import sys
from typing import Optional

# Ensure UTF-8 output encoding across all platforms including Windows legacy cmd/powershell
if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

from config import settings
from guide import GuideError, PakistanGuideBot

console = Console()


def print_banner() -> None:
    """Display an attractive welcome banner."""
    welcome_text = (
        "[bold cyan]Pakistan Capitals & Heritage AI Guide[/bold cyan]\n"
        "[dim]Powered by Google Gemini 3.6 Flash[/dim]\n\n"
        "[italic green]Explore the history, culture, geography, and landmarks of "
        "Pakistan's federal, provincial, and ancient capitals![/italic green]"
    )
    console.print(Panel(welcome_text, border_style="bright_blue", expand=False))
    console.print(
        "[dim]Commands: [bold yellow]/help[/bold yellow] for help | "
        "[bold yellow]/reset[/bold yellow] to clear history | "
        "[bold yellow]/history[/bold yellow] to view turns | "
        "[bold yellow]exit[/bold yellow] or [bold yellow]quit[/bold yellow] to exit[/dim]\n"
    )


def print_help() -> None:
    """Display available interactive commands."""
    table = Table(title="Available Commands", border_style="cyan")
    table.add_column("Command", style="bold yellow", justify="left")
    table.add_column("Description", style="white", justify="left")

    table.add_row("/help", "Show this command helper menu")
    table.add_row("/reset", "Clear conversation memory and start fresh")
    table.add_row("/history", "Display a summary of questions and answers in this session")
    table.add_row("exit / quit / q", "Exit the application")
    console.print(table)


def show_history_table(bot: PakistanGuideBot) -> None:
    """Print the recorded conversation history in a styled table."""
    history = bot.history
    if not history:
        console.print("[dim italic]No conversation history yet.[/dim italic]\n")
        return

    table = Table(title="Session Conversation History", border_style="magenta")
    table.add_column("Turn", style="bold cyan", width=6)
    table.add_column("Role", style="bold yellow", width=12)
    table.add_column("Content Snippet", style="white")

    turn = 1
    for item in history:
        role = "You" if item["role"] == "user" else "Gemini"
        snippet = item["text"]
        if len(snippet) > 120:
            snippet = snippet[:117] + "..."
        table.add_row(str(turn), role, snippet)
        if item["role"] == "model":
            turn += 1

    console.print(table)
    console.print()


def ask_and_display(bot: PakistanGuideBot, question: str, turn_idx: Optional[int] = None) -> None:
    """Send question to bot and render formatted markdown response."""
    turn_prefix = f"[Turn {turn_idx}] " if turn_idx is not None else ""
    console.print(f"\n[bold blue]> {turn_prefix}You:[/bold blue] {question}")

    # Use interactive spinner only when attached to a real interactive terminal
    try:
        if sys.stdout.isatty():
            with console.status("[bold green]Thinking & exploring Pakistan's heritage...[/bold green]", spinner="dots"):
                answer = bot.ask(question)
        else:
            answer = bot.ask(question)
    except GuideError as err:
        console.print(f"[bold red]{err}[/bold red]\n")
        return

    console.print(
        Panel(
            Markdown(answer),
            title=f"[bold green]Gemini Guide {turn_prefix}[/bold green]",
            border_style="green",
            expand=False,
        )
    )
    console.print()


def run_fixed_count_mode(bot: PakistanGuideBot, num_questions: int) -> None:
    """Run interactive loop for a specified number of questions."""
    console.print(f"[bold cyan]Starting session for {num_questions} question(s)...[/bold cyan]\n")

    for i in range(1, num_questions + 1):
        try:
            user_question = console.input(f"[bold yellow]Question {i}/{num_questions}: [/bold yellow]").strip()
            if not user_question:
                console.print("[dim]Empty input skipped.[/dim]")
                continue

            if user_question.lower() in ("exit", "quit", "q"):
                console.print("[yellow]Session ended early by user.[/yellow]")
                break

            ask_and_display(bot, user_question, turn_idx=i)
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Interrupted by user. Exiting...[/yellow]")
            break

    console.print("[bold green]Finished questions session![/bold green]")
    show_history_table(bot)


def run_interactive_mode(bot: PakistanGuideBot) -> None:
    """Run continuous conversational loop."""
    print_banner()
    turn = 1

    while True:
        try:
            user_input = console.input(f"[bold yellow][{turn}] Ask a question > [/bold yellow]").strip()

            if not user_input:
                continue

            # Command routing
            if user_input.lower() in ("exit", "quit", "q", ":q"):
                console.print("[bold cyan]Shukriya! Thanks for exploring Pakistan's heritage. Khuda Hafiz![/bold cyan]")
                break

            if user_input.lower() == "/help":
                print_help()
                continue

            if user_input.lower() == "/reset":
                bot.reset_conversation()
                turn = 1
                console.print("[bold green]Conversation history reset![/bold green]\n")
                continue

            if user_input.lower() == "/history":
                show_history_table(bot)
                continue

            ask_and_display(bot, user_input, turn_idx=turn)
            turn += 1

        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold cyan]Session closed. Khuda Hafiz![/bold cyan]")
            break


def main() -> None:
    """CLI argument parsing and application entrypoint."""
    parser = argparse.ArgumentParser(
        description="Pakistan Capitals & Heritage Guide powered by Google Gemini",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "query",
        nargs="?",
        help="Optional single question to ask immediately from the command line",
    )
    parser.add_argument(
        "-c",
        "--count",
        type=int,
        default=None,
        help="Run in fixed question count mode (e.g. --count 3)",
    )
    parser.add_argument(
        "-m",
        "--model",
        default=settings.model_name,
        help="Specify Gemini model name to use",
    )

    args = parser.parse_args()

    try:
        bot = PakistanGuideBot(model_name=args.model)
    except Exception as e:
        console.print(f"[bold red]Initialization Error:[/bold red] {e}")
        sys.exit(1)

    # Mode 1: Single query from CLI arguments
    if args.query:
        ask_and_display(bot, args.query)
        return

    # Mode 2: Fixed question count mode
    if args.count is not None:
        if args.count <= 0:
            console.print("[bold red]Please provide a positive number of questions.[/bold red]")
            sys.exit(1)
        run_fixed_count_mode(bot, args.count)
        return

    # Mode 3: Default continuous interactive chat
    run_interactive_mode(bot)


if __name__ == "__main__":
    main()
