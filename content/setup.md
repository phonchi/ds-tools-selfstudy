# Set up your computer

Before the first class, you need a terminal, Git, a GitHub account, uv, an editor and OpenCode. You will use them to make a small project that another person can download and run. Choose the tab for your operating system and follow it from top to bottom. Then work through the sections shared by everyone. You do not need to buy an AI subscription. Keep your terminal open as you work, and record any error messages. The final checklist tells you how to demonstrate that your setup is ready. If your laptop cannot run the software, use the browser-based route at the end.

## Choose your terminal and install Git {#install}

Every tool in this course is started by typing a line of text, and from week 2 a coding agent types such lines on your computer. You can check what it does only if you can read them.

If all of this is new, install a terminal and Git with this section, then read [First steps](first_steps.html) before you go on. It explains every command that the rest of this page uses.

A terminal is a window in which you type commands. The shell is the program that interprets them. The course examples usually use Bash. PowerShell is a different shell, so file management commands sometimes differ even though commands such as `git` and `uv` look identical. Choose a route and stay with it. Installing a tool in Windows does not automatically install it inside Linux.

::::tabs
== Windows (WSL2)
We recommend Windows Subsystem for Linux (WSL). It lets you run Linux tools on your Windows computer. This installation route requires Windows 10 version 2004 (build 19041) or later, or Windows 11. Open PowerShell as administrator and enter the following command.

```powershell
wsl --install
```

Restart Windows before continuing. Open Ubuntu from the Start menu and create a Linux username and password. If WSL is already installed but Ubuntu is missing, run `wsl --install -d Ubuntu` in PowerShell and follow its prompts. After Ubuntu is ready, open PowerShell again and check the distribution:

```powershell
wsl -l -v
```

The version column should say 2 for Ubuntu. Consult [Microsoft's WSL guide](https://learn.microsoft.com/en-us/windows/wsl/install) if the installation is already present or fails. From now on, type Linux commands in Ubuntu, not in the administrator window. Install Git there.

```bash
sudo apt-get install git
git --version
```

Keep your coursework in your Linux home folder. You can open it with VS Code on Windows using its WSL extension.

== Windows (PowerShell)
Download and run the [Git for Windows installer](https://git-scm.com/install/windows), including its credential manager. Or, if you have WinGet, use:

```powershell
winget install --id Git.Git -e --source winget
```

Close and reopen PowerShell after installation. Use PowerShell for this page and translate Bash-specific file operations as needed using the tabs. Git Bash, included with Git for Windows, can also run many shell examples.

== macOS
Open Terminal from Applications, Utilities. If Git is missing, use Apple's command line tools or Homebrew if it is already installed.

```bash
xcode-select --install
```

```bash
brew install git
```

Choose either method. See [Git for macOS](https://git-scm.com/install/mac). Allow the installation to finish before trying Git.

== Linux
Open your terminal. On Debian or Ubuntu:

```bash
sudo apt-get install git
```

For Fedora use `sudo dnf install git`. See [Git for Linux](https://git-scm.com/install/linux) for other distributions. If you do not have administrator access, ask your administrator or use the browser route.
::::

On every system, open a normal terminal and type:

```bash
git --version
pwd
ls
```

The version command should begin with `git version`. The remaining commands show where you are and what is there. In PowerShell, both names also work. A command that prints a version has proved that the shell can find and execute that program. It has not yet proved that you can access a repository online.

:::quiz
Git works in PowerShell but Ubuntu says command not found. What is the likely reason?
- [ ] Your GitHub password is wrong. :: The local version command requires no account. Changing a password cannot make an executable appear on Ubuntu’s PATH.
- [x] Ubuntu has a separate installation. :: Install Git inside Ubuntu for the WSL route. Its own shell searches its own executable locations.
- [ ] The data are missing. :: Git can start without a dataset, so copying the CSV cannot repair a missing executable.
- [ ] Your Python code is invalid. :: Git does not run Python when printing its version, so editing the script cannot change this error.
:::

## Your name and your account {#account}

When a shared project contains a wrong number, the first question is "who changed this, when, and why?". Git can answer only if every save carries a name. And your partner can use your work only if it is stored in a place that both of you can reach.

A commit is a saved version of your project with a message and an author. Git records a name and an email with each commit. GitHub is a website that stores and shares Git repositories. You need both a local identity for Git and permission to upload to GitHub. These are different mechanisms.

Create an account at [GitHub](https://github.com/signup), verify your email and open Settings, Emails. Enable email privacy and copy the exact no-reply address shown there. Use the address provided for your own account. See the [GitHub email guide](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address).

```bash
git config --global user.name "Your Name"
git config --global user.email "YOUR-NOREPLY-ADDRESS"
git config --global user.name
git config --global user.email
```

Replace the quoted strings. The result should show your chosen name followed by your own no-reply address. A no-reply address avoids recording your ordinary email in the project history. Your Git name can be different from your GitHub username. The email helps GitHub associate the commits with the correct account.

For login, install GitHub CLI from [its official installation page](https://cli.github.com/) for the system where you run Git. On macOS with Homebrew, use `brew install gh`. On Linux, follow the distribution link on that page. On native Windows, you may use the Git credential manager installed with Git for Windows instead. It should offer a browser sign-in when you first push over HTTPS. See the [GitHub credential guide](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git).

If you installed GitHub CLI, run:

```bash
gh auth login
gh auth status
```

Choose GitHub.com, HTTPS and browser login, and agree to authenticate Git with your GitHub credentials when asked. Complete the browser flow. See [gh auth login](https://cli.github.com/manual/gh_auth_login). The status should identify your account. Keep login credentials out of your terminal transcripts, README and repository. If you have a university account and a personal account, check which one the browser chose.

:::quiz
Your local commit succeeds but pushing to origin reports permission denied. Which operation, once successful, demonstrates write access to the remote?
- [ ] Setting user.name. :: This only changes commit metadata; the server has not yet accepted a request from your account.
- [ ] Reading your local README. :: No remote computer is involved when you read a local file, so this cannot test write permission.
- [ ] Running git --version. :: That only finds a program on your PATH; authentication happens when Git contacts the remote.
- [x] Successfully pushing to your own remote. :: The server has accepted a write using your current credentials; the committed branch is available online.
:::

## Install uv and your editor {#uv}

A script that runs on your laptop often fails on a classmate's, because their copy of a library is older or newer. This step gives everyone in the class the same libraries.

Python projects need libraries. A virtual environment is a folder containing a Python interpreter and installed libraries for a particular project. The tool uv reads the project's requirements and lock file to prepare this environment. You will not need to activate it by hand if you use `uv run`. Use the installation route from the [official uv guide](https://docs.astral.sh/uv/getting-started/installation/).

::::tabs
== WSL, macOS, Linux
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
== Native PowerShell
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
::::

These commands download and execute the official installer. Use the link above to inspect the script before running it if you wish. On a managed computer, an administrator may need to perform installation. Reopen your terminal and run `uv --version`. It should print a line beginning with `uv`. The exact version depends on when you install it.

Install Visual Studio Code (VS Code) using the installer for your operating system from the [VS Code setup guide](https://code.visualstudio.com/docs/setup/setup-overview). In VS Code, open Extensions and install the Python extension from Microsoft. For WSL, install the WSL extension in the Windows editor and follow the [WSL editor guide](https://code.visualstudio.com/docs/remote/wsl). You should be able to open a folder from the Linux terminal using `code .`. On macOS, use the Command Palette to install the shell command if it is not available, or open the folder through the File menu. See the [macOS editor guide](https://code.visualstudio.com/docs/setup/mac).

An editor can display the right code and run the wrong interpreter. Notice which terminal the editor opens. If you select an interpreter in VS Code, choose the one in your project's `.venv` after synchronising the project. The course commands still use `uv run` so they specify the environment explicitly.

:::quiz
Your editor shows the project, but Python cannot import pandas. Which check is most informative?
- [x] Try the import through uv run in the project root. :: This checks the project’s environment directly. If the import works there, investigate the editor’s interpreter selection.
- [ ] Change the CSV filename. :: An import fails before the CSV is opened, so changing its filename cannot supply the missing package.
- [ ] Create another GitHub account. :: Account identity does not select Python; inspect which interpreter runs the command instead.
- [ ] Delete the lock file. :: This removes the recorded dependency selection and could introduce different versions without fixing the interpreter.
:::

## Install OpenCode {#agent}

In week 2 you will hand a task to a program that edits files and runs commands for you. Install it now, so that the class can be about judging its work and not about installation.

A coding agent can read files, propose edits and run commands. This course uses [OpenCode](https://opencode.ai/docs/), version 2. If you already have version 1, remove it first in the way you installed it, because both versions use the command name `opencode`.

::::tabs
== WSL, macOS, Linux
```bash
curl -fsSL https://opencode.ai/v2/install | bash
```
== Native Windows
If you already have Node.js and npm:

```powershell
npm install -g @opencode/cli
```

Otherwise download the Windows program from the [installation page](https://opencode.ai/docs/), extract it to a folder and add that folder to PATH. The npm command also works on Linux and macOS.
::::

Reopen the terminal and run `opencode --version`. It must print a version that begins with 2. If it prints 1.x, your shell still finds an older copy: `which -a opencode` (in PowerShell, `Get-Command opencode -All`) lists all of them. Older pages on the web describe version 1, whose configuration file looks different. Once you have the project below, run `opencode` inside that folder. The file `opencode.json` requests the course model `opencode/big-pickle` and tells OpenCode to ask you before it edits a file, runs a shell command, fetches a web page or leaves the project folder. If the free model is unavailable, complete the lab manually. You do not need to enter payment details to do the course exercises.

Use only the public course snapshot and non-sensitive exercise files. According to the [model privacy information](https://opencode.ai/docs/console/models/), Big Pickle is temporarily free and submitted information may be used for model improvement. Keep private research, student records and credentials outside the project.

The agent must read the project's AGENTS.md. Keep control of edits and shell commands. In particular, you decide whether a change belongs in your repository. An agent saying that tests pass is a claim. Run the tests yourself and read the diff before committing.

## Take only the course project {#download}

All examples in this course use one small project about the bicycles on one bridge. You need your own copy, so that you can change it, and even break it, without harm.

The course website repository contains teaching materials as well as your working project. You need the contents of its starter folder, including hidden configuration files, rather than the entire website history. The example address below is a placeholder for the course download address. If your teacher gives you a different address, substitute it in the clone command.

Choose a parent folder that you can find again, such as your home folder. Make sure a folder named bridge-lab does not already exist there.

::::tabs
== WSL, macOS, Linux
```bash
cd ~
git clone https://github.com/phonchi/ds-tools-selfstudy course-download
cp -R course-download/starter bridge-lab
cd bridge-lab
ls -a
```
== Native PowerShell
```powershell
cd ~
git clone https://github.com/phonchi/ds-tools-selfstudy course-download
Copy-Item -Recurse course-download/starter bridge-lab
cd bridge-lab
Get-ChildItem -Force
```
::::

You should see `pyproject.toml`, `uv.lock`, `README.md`, `.gitignore`, `.gitattributes`, `opencode.json` and the source, data, test and lab folders. Do not copy the parent repository's hidden .git folder. Your new repository starts at bridge-lab; the course-download folder stays separate. If you download a ZIP instead, extract it first, then copy the starter folder and rename the copy.

```bash
uv sync
uv run pytest -q
uv run python labs/lab1_figure.py
```

Run these from bridge-lab, the folder containing pyproject.toml. The lock file holds resolved package versions. uv prepares the environment from the project requirements. For a strict check that the existing lock file is current, use `uv sync --locked`, as described in the [uv syncing guide](https://docs.astral.sh/uv/concepts/projects/sync/). The tests compare the snapshot data with recorded file hashes and expected table shapes. The figure script reads the local snapshot and saves a figure. You should be able to open figs/lab1.png in your editor or file browser.

:::check Expected results for the unmodified project
Look for the test summary containing `2 passed`. Elapsed time will vary. The figure script prints weekday and weekend means. At hour 8 they should be 428.9 and 61.9; at hour 17 they should be 372.8 and 142.1. These values are rounded means for the 2025 subset of the supplied snapshot. If your copy has changed, investigate any difference before class.
:::

:::quiz
Your shell is inside labs and the figure cannot save into figs. What should you try first?
- [ ] Make a new empty data folder in labs. :: The source data belong in the project root. A new empty directory under labs will not contain the snapshot.
- [ ] Reinstall Git. :: Git has no role in saving a plot; reinstalling it leaves the relative output path exactly as it was.
- [x] Return to bridge-lab and run the documented command. :: Relative output paths start at the current folder, so returning to bridge-lab makes figs resolve correctly.
- [ ] Remove the failing save command. :: Removing the save command hides the path error but leaves the next reader without a reproducible figure.
:::

## Record your first commit {#commit}

A **commit** is a save point of your project, and a **repository** is the folder with all its saves ([First steps](first_steps.html#git) shows this slowly with one small file). You make the first save now, so that whatever you try during the course, you can always come back to a project that works.

Initialise a fresh repository in bridge-lab. Before you add anything to the history, inspect the file list. A virtual environment is generated for each computer and is excluded by .gitignore. The raw snapshot, requirements and lock file should travel with the code. The figure generated by the earlier command is a derived file. In your editor, append the following pattern to .gitignore so that generated PNG files stay out of the initial commit while figs/.gitkeep remains tracked.

```text
figs/*.png
```

```bash
git init -b main
git add .gitignore .gitattributes README.md AGENTS.md opencode.json pyproject.toml uv.lock
git add data/raw src labs tests figs/.gitkeep
git status --short
git diff --staged --stat
git commit -m "Start from the course project"
git status --short
git log -1 --oneline
```

The status after the commit should print nothing if you made no further edits. The log should end with your commit message, preceded by a hash whose value depends on the author, date and content.

Create a new empty repository called bridge-lab on GitHub. Choose private visibility if you prefer. Leave the initial README, licence and ignore file options unchecked because your project already has files. Copy its HTTPS URL. Replace YOUR-NAME in the following command with your GitHub username.

```bash
git remote add origin https://github.com/YOUR-NAME/bridge-lab.git
git push -u origin main
```

If the push succeeds, refresh the repository page in the browser. The top level should show your README and the same files you committed. This is your first remote backup and the place where another person can find your exact version. Never put passwords or tokens into a remote URL.

:::quiz
You staged README.md and the other starter files, committed successfully, and made no further changes. What should git status --short show?
- [x] Nothing. :: The working folder and staging area agree with the commit if you changed nothing else.
- [ ] The entire data file. :: Status lists paths with changes rather than file contents; the committed CSV should be absent from this output.
- [ ] Every installed package. :: The environment is ignored by the starter .gitignore; the lock file records dependencies instead.
- [ ] Your GitHub password. :: Status reports local repository state and does not display authentication credentials or contact GitHub.
:::

## Before the first class {#checklist}

Use this table as a checklist. Keep the actual output of each command if a check fails. Version strings, commit hashes and local paths are specific to your computer.

| Command or action | Expected output or observation |
|---|---|
| git --version | Starts with git version |
| git config --global user.email | Your copied no-reply address |
| gh auth status (if using gh) | Your logged-in account |
| uv --version | Starts with uv |
| opencode --version | A version that begins with 2 |
| uv sync | Successful exit and a project environment |
| uv run pytest -q | 2 passed |
| uv run python labs/lab1_figure.py | The table above and figs/lab1.png |
| git status --short | Empty immediately after commit |
| git log -1 --oneline | A hash and Start from the course project |
| Open remote in browser | Your committed files appear |

:::exercise Find the project root
Your terminal is in bridge-lab/data/raw. You want to rerun the tests. What should you do before running the command?
---solution---
```bash
cd ../..
uv run pytest -q
```
The two parent movements take you from raw to data and then to bridge-lab. Use pwd to confirm that the final folder is bridge-lab, then check that pyproject.toml is present. The unchanged snapshot should give a summary containing 2 passed. If the command instead reports a missing project or no tests, compare your current folder with the intended root before changing any files. The expected test result checks both file digests and shapes.
:::

If a check fails, look at the first command that failed. Fix it and repeat that command before moving on. Keep the original message so that a classmate can distinguish a network problem from a mistake in a path or program.

| Symptom | Check | Action |
|---|---|---|
| Command not found | PATH, the list of folders searched for executables | Reopen the terminal, check the installer output and add the documented binary directory to PATH |
| Download times out or certificate error | Campus proxy or filtered access | Ask campus IT for its supported proxy and certificate settings; try an authorised network |
| PowerShell refuses scripts | Execution policy | Use the documented uv installer command or ask the administrator |
| File is locked or online-only | Project in OneDrive | Move a local copy to a non-synchronised working folder |
| Snapshot hash differs | Line endings or edited data | Obtain a fresh untouched copy; keep .gitattributes |
| WSL path is confusing | pwd shows /mnt/c rather than Linux home | Copy the project into your WSL home, open that copy with VS Code WSL |
| Authentication rejected | Wrong browser account or expired credentials | Sign in again and confirm access to the intended repository |

:::quiz
A snapshot checksum fails but the CSV looks identical in an editor. What should you do?
- [ ] Edit the expected hash so the test passes. :: Replacing the expected digest would make the changed bytes acceptable and destroy the comparison against the supplied snapshot.
- [x] Restore the original file and investigate line endings. :: Hashes depend on the bytes, including newline characters, so restore the file and check whether Git altered its endings.
- [ ] Ignore all failing tests. :: Ignoring the failure leaves you unable to establish that your input matches the supplied snapshot.
- [ ] Install another editor. :: The bytes can differ regardless of which editor displays them; compare the actual file bytes before changing tools.
:::

## If installation is blocked {#fallback}

Use [GitHub Codespaces](https://docs.github.com/en/codespaces/quickstart) if your laptop cannot install software but you have browser access. Check your included allowance and any charges before creating a codespace. A codespace provides an editor and terminal on a remote machine.

If you already published bridge-lab, open that repository on GitHub, choose Code, Codespaces, and create a codespace. If you have not yet created your own repository, create it first on GitHub with an initial README so it has a branch. Open a codespace on **your own repository**. This matters because the default codespace credentials normally permit writes to the repository that created the codespace; a codespace on the course repository may lack permission to push to yours. See the [authentication guide](https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-authentication-to-a-repository).

In the codespace terminal, confirm you are in your own repository under /workspaces and that origin points to your GitHub account. For a new project with only the initial README, download the course project to a separate temporary folder and copy the starter contents into the current repository:

```bash
pwd
git remote -v
download_dir=$(mktemp -d)
git clone https://github.com/phonchi/ds-tools-selfstudy "$download_dir/course"
cp -R "$download_dir/course/starter/." .
```

The dot after starter/ means its contents, including hidden configuration files. If you already populated your project, skip the download and copy. Keep the project in /workspaces, since changes elsewhere may disappear during a container rebuild ([storage guide](https://docs.github.com/en/codespaces/developing-in-a-codespace/rebuilding-the-container-in-a-codespace)). Install uv in the Linux terminal if missing, then run the sync, test and figure commands above. Set your Git identity, add the generated-figure exclusion and stage the intended files as in the first-commit section. Your codespace is already a clone of your own repository, so skip git init and git remote add. Commit, check git remote -v and run git push. Confirm that the files appear in your own GitHub repository.

After verifying your work is pushed, open [Your Codespaces](https://github.com/codespaces), use the menu beside your codespace and select **Stop codespace**. Closing the browser tab alone leaves the remote machine running until inactivity timeout. A stopped codespace still uses storage. Delete an unneeded codespace only after checking that its work is preserved. See the [stopping guide](https://docs.github.com/en/codespaces/developing-in-a-codespace/stopping-and-starting-a-codespace). If free resources are unavailable, tell the lecturer before the first class.

If you cannot connect to the network at all, bring your computer and the error message to the first class. You can follow the lecture without a working installation and repair it afterwards.

:::cards
- Terminal :: Window for typing commands and reading their output.
- Shell :: Program that interprets commands.
- PATH :: List of locations searched for executable commands.
- Git :: Local version control system.
- GitHub :: Hosting and collaboration service for repositories.
- Virtual environment :: Project-specific Python and installed packages.
- Lock file :: Resolved dependency information used to reproduce the environment.
- Commit :: Recorded snapshot with author and message.
- Remote :: Another repository identified by a URL.
- Snapshot hash :: Digest of the file bytes, used here to detect changes.
- Working directory :: Folder from which relative paths are resolved.
- Codespace :: Remote development environment accessible through an editor or browser.
:::
