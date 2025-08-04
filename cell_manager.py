
#!/usr/bin/env python3

import urllib.request
import zipfile
import sys
import os
import shutil
import math
import io
from time import sleep
import textwrap
import requests
from io import BytesIO
import re

ANSI_ESCAPE_RE = re.compile(r'\x1B\[[0-?]*[ -/]*[@-~]')

green= "\033[32m"
reset = "\033[0m"

_layout_context = {
    "left_margin": 0,
    "box_width": 60
}

BRK_PATHS = [
    "/home/pi/prison/source/cells/brk/",
    "/home/pi/prison/resources/images/cells/brk/",
    "/home/pi/prison/resources/sounds/cells/brk/",
]

PI_PATHS = [
    "/home/pi/prison/source/cells/pi/",
    "/home/pi/prison/resources/images/cells/pi/",
    "/home/pi/prison/resources/languages/cells/pi/",
    "/home/pi/prison/resources/sounds/cells/pi/",
]

cell_data = [
    {"cellId": 30, "cellName": "basket"},
    {"cellId": 33, "cellName": "boxes"},
    {"cellId": 34, "cellName": "bullet"},
    {"cellId": 35, "cellName": "cliffhanger"},
    {"cellId": 36, "cellName": "colorblind"},
    {"cellId": 37, "cellName": "copycat"},
    {"cellId": 38, "cellName": "devilsisland"},
    {"cellId": 39, "cellName": "dive"},
    {"cellId": 40, "cellName": "einstein"},
    {"cellId": 43, "cellName": "flashdance"},
    {"cellId": 44, "cellName": "flipper"},
    {"cellId": 46, "cellName": "gates"},
    {"cellId": 48, "cellName": "greenmile"},
    {"cellId": 50, "cellName": "handson"},
    {"cellId": 51, "cellName": "hitman"},
    {"cellId": 52, "cellName": "inca"},
    {"cellId": 53, "cellName": "joker"},
    {"cellId": 54, "cellName": "kettlebell"},
    {"cellId": 55, "cellName": "lasergun"},
    {"cellId": 56, "cellName": "maps"},
    {"cellId": 57, "cellName": "mastermind"},
    {"cellId": 58, "cellName": "thehub"},
    {"cellId": 59, "cellName": "memory"},
    {"cellId": 60, "cellName": "minefield"},
    {"cellId": 61, "cellName": "music"},
    {"cellId": 62, "cellName": "penalty"},
    {"cellId": 63, "cellName": "pyramid"},
    {"cellId": 64, "cellName": "riot"},
    {"cellId": 65, "cellName": "rooftop"},
    {"cellId": 66, "cellName": "sharkbay"},
    {"cellId": 67, "cellName": "slipperyslope"},
    {"cellId": 68, "cellName": "sourcecode"},
    {"cellId": 71, "cellName": "submarine"},
    {"cellId": 72, "cellName": "theburglar"},
    {"cellId": 73, "cellName": "thedocks"},
    {"cellId": 74, "cellName": "thenest"},
    {"cellId": 75, "cellName": "theprison"},
    {"cellId": 76, "cellName": "thesewers"},
    {"cellId": 77, "cellName": "wire"},
    {"cellId": 78, "cellName": "tilt"},
    {"cellId": 79, "cellName": "tower"},
    {"cellId": 80, "cellName": "ventilation"},
    {"cellId": 81, "cellName": "waterfall"},
    {"cellId": 82, "cellName": "workout"},
    {"cellId": 83, "cellName": "catch"},
    {"cellId": 84, "cellName": "thevault"},
    {"cellId": 85, "cellName": "zion"},
    {"cellId": 86, "cellName": "visitors"},
    {"cellId": 88, "cellName": "studio21"},
    {"cellId": 89, "cellName": "whackamole"},
    {"cellId": 90, "cellName": "thegym"},
    {"cellId": 91, "cellName": "shipyard"},
    {"cellId": 92, "cellName": "butcherslane"},
    {"cellId": 97, "cellName": "boilerrom"},
    {"cellId": 98, "cellName": "cellblocknorth"}
]


chosen_cell = None

      

def cell_print():

    cols = 3
    col_width = 26

    # Sort and calculate layout
    sorted_cells = sorted(cell_data, key=lambda x: x["cellId"])
    total = len(sorted_cells)
    rows = math.ceil(total / cols)

    # Pad cells for full grid
    padded_cells = sorted_cells + [{}] * (rows * cols - total)
    columns = [padded_cells[i * rows:(i + 1) * rows] for i in range(cols)]

    # Build content lines for render_layout
    content_lines = []
    for row in range(rows):
        line = ""
        for col in range(cols):
            cell = columns[col][row]
            if "cellId" in cell:
                entry = f"{cell['cellId']:2}. {cell['cellName'].capitalize()}"
                line += entry.ljust(col_width)
        content_lines.append(line.rstrip())

    # Render with layout
    render_layout(
        content_lines=content_lines,
        title=f"{green}AVAILABLE CELLS{reset}",
        content_indent=2,
        box_width=col_width * cols
    )



def select_cell():
    global chosen_cell

    while True:
        left_pad = " " * (_layout_context["left_margin"] + 2)
        choice = input(f"{left_pad}Enter a Cell number to continue:  ")
        print("\n")

        if not choice.isdigit():
            render_footer("Invalid input. Please enter a number.")
            continue

        number = int(choice)
        match = next((cell for cell in cell_data if cell["cellId"] == number), None)

        if match:
            chosen_cell = match["cellName"]
            render_footer(f"You selected: \033[92m{chosen_cell.capitalize()}\033[0m")
            break
        else:
            render_footer("Invalid number. Please choose from the list.")




def download_git(url, token, extract_to):
    try:
        render_footer(f"Downloading from: {url}")
        headers = {"Authorization": f"token {token}"}
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()

        zip_data = BytesIO()
        downloaded = 0
        chunk_size = 8192

        render_footer("Downloading (size unknown)...")
        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk:
                zip_data.write(chunk)
                downloaded += len(chunk)
                progress = f"\033[94mDownloaded: {round(downloaded / 1024 / 1024, 2)} MB\033[0m"
                sys.stdout.write("\r" + " " * 40)  # clear previous line
                sys.stdout.write("\r" + " " * (_layout_context["left_margin"] + 2) + progress)
                sys.stdout.flush()


        render_layout(
            content_lines=[f"Unzipping to: {os.path.abspath(extract_to)}"],
            title="Unzipping the file",
            content_indent=4
        )
        zip_data.seek(0)
        with zipfile.ZipFile(zip_data) as z:
            z.extractall(path=extract_to)

        render_layout(
            content_lines=["Unzipping completed"],
            title="Unzipping the file",
            content_indent=4
        )
        sleep(2)

        # Locate extracted folder
        extracted_folder = None
        for item in os.listdir(extract_to):
            item_path = os.path.join(extract_to, item)
            if os.path.isdir(item_path) and item.startswith("it-projects"):
                extracted_folder = item_path
                break

        if not extracted_folder:
            raise Exception("Could not find extracted it-projects folder.")

        # Move everything except 'logging' and 'hdd.logging'
        target_dir = "/home/pi/prison"
        os.makedirs(target_dir, exist_ok=True)

        skip_dirs = {"logging", "hdd.logging"}

        for item in os.listdir(extracted_folder):
            if item in skip_dirs:
                render_layout(
                    content_lines=[f"Skipping '{item}'"],
                    title="Moving files",
                    content_indent=4
                )

                continue

            src_path = os.path.join(extracted_folder, item)
            dst_path = os.path.join(target_dir, item)

            if os.path.exists(dst_path):
                if os.path.isdir(dst_path):
                    shutil.rmtree(dst_path)
                else:
                    os.remove(dst_path)

            shutil.move(src_path, dst_path)
            render_layout(
                content_lines=[f"Moved '{item}' to {target_dir}"],
                title="Moving files",
                content_indent=4
            )
            sleep(0.3)

        # Remove the extracted folder
        shutil.rmtree(extracted_folder)
        render_layout(
            content_lines=[f"Removed downloaded it-projects folder"],
            title="Moving files",
            content_indent=4
        )
        sleep(2)

    except Exception as e:
        render_footer("Error during download, unzip, or move:")
        import traceback
        for line in traceback.format_exc().splitlines():
            print(line)

def clean_brk_folders():
    for path in BRK_PATHS:
        if os.path.exists(path):
            render_layout(
                content_lines=[f"Cleaning BRK folder: {path}"],
                title="Cleaning",
                content_indent=4
            )
            sleep(0.5)

            for item in os.listdir(path):
                full_path = os.path.join(path, item)
                if os.path.isdir(full_path):
                    shutil.rmtree(full_path)
                else:
                    os.remove(full_path)
        else:
            render_layout(
                content_lines=[f"BRK path does not exist: {path}"],
                title="Error",
                content_indent=4
            )



def clean_pi_folders(cell_name):
    for path in PI_PATHS:
        if os.path.exists(path):
            render_layout(
                content_lines=[f"Cleaning PI folder: {path} Except: {cell_name}"],
                title="Cleaning",
                content_indent=4
            )
            sleep(0.5)

            for item in os.listdir(path):
                full_path = os.path.join(path, item)
                if item.lower() != cell_name.lower() and os.path.isdir(full_path):
                    shutil.rmtree(full_path)
        else:
            render_layout(
                content_lines=[f"PI path does not exist: {path}"],
                title="Cleaning",
                content_indent=4
            )

    render_layout(
        content_lines=["Everything completed"],
        title="Done",
        content_indent=4
    )
    sleep(1)


def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')

def visible_length(text):
    """Returns the visible length of a string without ANSI color codes."""
    return len(ANSI_ESCAPE_RE.sub('', text))

def render_layout(content_lines, box_width=60, padding_top_bottom=1, title=None,
                  undertitle=None, content_indent=0, prompt=None, wrap_content=True):

    clear_screen()
    term_size = shutil.get_terminal_size((80, 24))
    term_width, term_height = term_size.columns, term_size.lines

    header_lines = []
    if title:
        header_lines.append(title.center(box_width - 2))
    if undertitle:
        header_lines.append(undertitle.center(box_width - 2))
    if header_lines:
        header_lines.append("")  # spacer

    # Prepare content with optional wrapping
    indent = " " * content_indent
    wrapped_content = []

    for line in content_lines:
        if wrap_content:
            wrapped_lines = textwrap.wrap(line, width=box_width - 2 - content_indent)
            for wrapped_line in wrapped_lines:
                wrapped_content.append(indent + wrapped_line)
        else:
            wrapped_content.append(indent + line)

    full_content = header_lines + wrapped_content

    if prompt:
        full_content.append("")

    total_height = len(full_content) + padding_top_bottom * 2 + 2
    top_margin = max((term_height - total_height) // 2, 0)
    left_margin = max((term_width - box_width) // 2, 0)

    horizontal_border = "┌" + "─" * (box_width - 2) + "┐"
    bottom_border = "└" + "─" * (box_width - 2) + "┘"
    side_border = "│"

    print("\n" * top_margin, end="")
    print(" " * left_margin + horizontal_border)

    for _ in range(padding_top_bottom):
        print(" " * left_margin + f"{side_border}{' ' * (box_width - 2)}{side_border}")

    for i, line in enumerate(full_content):
        padding = (box_width - 2) - visible_length(line)
        formatted = line + " " * max(padding, 0)

        print(" " * left_margin + f"{side_border}{formatted}{side_border}")

    for _ in range(padding_top_bottom):
        print(" " * left_margin + f"{side_border}{' ' * (box_width - 2)}{side_border}")

    print(" " * left_margin + bottom_border)

    # Input prompt (visually matches the box)
    if prompt:
        return input(" " * (left_margin + 2) + prompt)

    # Update layout context for footer
    _layout_context["left_margin"] = left_margin
    _layout_context["box_width"] = box_width

    if prompt:
        user_input = input(" " * (left_margin + 2) + prompt)
    else:
        user_input = None

    return {"input": user_input, "box_width": box_width, "left_margin": left_margin}


def render_footer(text):
    """
    Prints a single line below the layout box, aligned with it.
    """
    margin = _layout_context["left_margin"]
    print(" " * (margin + 2) + text)


def add_name_piscript():
    script_path = "/home/pi/pi_script.sh"
    global chosen_cell  # assumes this is defined

    left_pad = " " * (_layout_context["left_margin"] + 2)

    if not chosen_cell:
        chosen_cell = input(f"{left_pad}Enter the cell name: ").strip().lower()

    try:
        with open(script_path, "r") as file:
            lines = file.readlines()

        for i, line in enumerate(lines):
            if "pi_main_cell.py" in line:
                cleaned = line.lstrip("#").strip()
                new_line = f"python /home/pi/prison/source/main/python/pi_main_cell.py {chosen_cell};\n"
                lines[i] = new_line
                break 

        with open(script_path, "w") as file:
            file.writelines(lines)

        render_layout(
            content_lines=[f"Updated pi_script.sh with: {chosen_cell}"],
            title="Completed",
            content_indent=4
        )
        sleep(1)

    except Exception as e:
        print(f"Failed to update pi_script.sh: {e}")





def show_menu():

    options = [
        f"{green}1. Install Python3 cells from GitHub{reset}",
        f"{green}2. Recover a python2.7 cell{reset}",
        f"{green}3. Will be added later{reset}",
        f"{green}4. Exit{reset}"
    ]
    choice = render_layout(
        content_lines=options,
        title="PRISON ISLAND",
        undertitle="Cell Manager",
        content_indent=4,
        prompt="Enter your choice: "
    )
    return choice




def main():
    while True:

        choice = show_menu()
        
        if choice == "1":
            cell_print()
            select_cell()
            url = 'https://github.com/PrisonIslandAB/it-projects/archive/refs/heads/release.zip'
            git_token = os.getenv("GITHUB_TOKEN")
            extraction = "/home/pi/"
            download_git(url, git_token, extraction)
            clean_brk_folders()
            clean_pi_folders(chosen_cell.lower())
            add_name_piscript()

        elif choice == "2":
            print("WIll be added later")
            
        elif choice == "3":
            print("WIll be added later")
            
        elif choice == "4":
            render_layout(
                content_lines=["Exiting..."],
                title="Goodbye",
                box_width=50,
                content_indent=4
            )
            sleep(1)
            clear_screen()

            break
        
        else:
            print("Invalid choice. Please enter 1,2,3 or 4.")
            
if __name__=="__main__":
    main()
    


