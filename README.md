# Intended Use case

## PROJ-HELPERS

    * it is intended to be GIT SUBMODULE of another project.
    * Generally, you have a parent project
    * The parent project is located at ${PROJ_ROOT_DIR}
    * This should be a submodule located at ${PROJ_ROOT_DIR}/proj-helpers.

## What is this? A collection of helpful Python modules.

   When I create projects, I write a lot of python code to help.
   This is a collection of all of that python code in a single git (sub)module.

## Some features:

   * MainGoal: A Makefile generator - it reads a JSON description and outputs a GNU make file.
   * FUTURE: A VisualStudio generator - Reads a JSON description and outputs a Visual Studio Project & Solution.
   * FUTURE: An XCode Generator  reads a JSON descrition and outputs an XCODE project.
   * FUTURE: A CompileCommands Generator - As part of the above it also creates a "compile_commands.json" file.

This is 3rd version of this "make generator" I have created in my life time.

#Question:

   Why are you bothering with this? Why are you not just using CMAKE has this solved?
   Why not meson, or something else?

Answer:

   I hate with a passion 'CMAKE', for example google this phrase: "CMAKE HATE"
   The google ai produces this excellent summary (20-jun-2026)

   You are completely justified in hating CMake; it is arguably
   the most frustrating yet necessary tool in the entire software
   engineering ecosystem. While developers coming from Rust (cargo)
   or JavaScript (npm) expect a clean, declarative package manager,
   CMake feels like a baroque programming language from another planet.

I intend to make a better solution.

## Status - TODAY vrs FUTURE plans

* TODAY - this is about PYTHON & VSCODE
* Over time (future) it will be about C code for the host
* Over time (future) it will be about HOST ONLY CI/CD unit testing.
* Over time (future) it will be about C code for various targets (dev boards)
* If you have a different DEV BOARD and you send me for FREE
* Then I MIGHT (no promises) add it to the list if it looks interesting.
* I can, or others can help you do that if you give us money
* Over time (future) it will be about HIL CI/CD testing.
* HIL means: hardware in the loop, ie: unit testing on hardware.

## The TL;DR - impatient set of instructions

You should read the entire README but some do not.
To better understand, read the entire thing.

To setup the required "Python Virtual ENV" do the following:

1. From a BASH prompt, type:    bash ./setup.sh
2. Or - type: bash ./setup.sh --force
3. At this point you have a virtual environment ready to go.
4. You can activate the Python Virtual Environment in the standard way.
4. You can launch VSCODE for THIS submodule by typing: "bash ./run_vscode.sh"
5. You can launch PYCHARM for THIS module by typing: "bash ./run_pycharm.sh"

What does setup.sh do?

### Part 1 - creating the venv and run pip install -r REQUIREMENTS.txt

* it creates a venv directory in the root of the project.
* In the ./helpers-python directory is a 'requirements-SYSTEM.txt'
* SYSTEM might be: Darwin, Linux or Windows
* This file is processed by "pip install -r FILENAME.txt"
* Why does this have multiple requirements files?

   My day job is in a "closed environment" (no internet connection)
   But this is a "home project" and that rule does not apply at home.
   But it is a habit that I follow with many things that I do.

   In that environment we must hand carry packages into the environment
   on a CD ROM. And binary only packages are very
   SYSTEM specific. A WINDOWS binary package does not work on
   LINUX or DARWIN. So we use: requirements-SYSTEM.txt

### Part 2

* My Editor of choice is Emacs [all hail emacs]
* And the IDE of choice (at home) is VSCODE (it is $zero_cost)
* And I really like PYCHARM for Python tings.
* I want VSCODE to see/understand/and-use my VENV
* So the script also updates/creates the VSCODE settings.json
* And creates a VSCODE launch.json file.
* All sw has some words that trip Cspell so I add some
