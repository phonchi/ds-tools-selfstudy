# First steps

This page is for you if you have written small programs before but have never used a terminal, Bash, Git or a diff. You will move between folders by typing, compare two files line by line, and save your work so that you can always go back. The example is the save file of a small adventure game, because Git works much like the save system of a game. Allow about 60 minutes, or read one part a day. You need a terminal and Git: follow [the first section of the set-up page](setup.html#install), then come back here. Type the commands yourself. Nothing is handed in.

## Talking to the computer by typing {#terminal}

Suppose you have 200 photos from a trip and want to put the year in front of every file name. With the mouse, this is the same small job 200 times, and next year you do it again. With one typed line it takes a second, and you can keep the line.

Many games have a **command console**: a hidden line in which you type an instruction instead of using the menus. It can do things that no menu offers. Some players go further, write their instructions into a file, and share it with others as a small **mod**. Your computer has such a console too.

- The **terminal** is the window in which you type.
- The **shell** is the program inside that window. It reads one line, does what the line says, prints the answer and waits for the next line.
- **Bash** is the name of the shell that we use. There are others. They follow the same idea with small differences.

| In a game | On your computer |
|---|---|
| the console | the terminal with the shell |
| one console command | one line of Bash |
| a mod: commands in a file that others can use | a **script**: commands in a file that others can run |

The comparison breaks in one important place. A console command changes a game world, and you can start a new game. The shell works on your **real files**.

:::key Why learn this, if there is a mouse?
**You can repeat it.** A click leaves no trace. A line can be copied, kept, and sent to a friend. **You can explain it.** "Click on the third folder" depends on the screen. `cd data` does not. **Other tools need it.** The programs of this course, and the AI agents of week 2, work by typing commands. To check what an agent does, you must be able to read them.
:::

You already know one program that works like this: a chat window. You write a line, press Enter, and get an answer. The difference is that the shell understands only exact commands. It does not guess what you mean.

Open your terminal. You see something like this, and a place to type:

```text
mei@laptop:~$
```

This is the **prompt**. It says "I am ready". Your own prompt looks a little different.

| Part | Meaning |
|---|---|
| `mei` | your user name |
| `laptop` | the name of the computer |
| `~` | the folder you are in now; `~` is short for your home folder |
| `$` | the end of the prompt; you type after it |

Books and websites often print the `$` in front of a command. **Do not type it.** On this site it is left out, so you can copy a command as it is.

Now type your first command and press Enter.

```bash run
echo "Hello, I am ready"
```

`echo` repeats what you give it. Most commands have this shape:

```text
command   options   what to work on
ls        -l        data
```

You can read it like a function call. `ls -l data` is close to `ls("data", long=True)`: a name first, then the arguments. The parts are separated by **spaces**, not by brackets and commas. This is why a file name with a space in it, such as `my notes.txt`, causes trouble. The shell sees two names. Write `"my notes.txt"` in quotation marks, or better, use names without spaces.

:::note Three keys that help from the first day
**Tab** completes a name that you have started to type. The **up arrow** brings back your last command. **Ctrl+C** stops a command that does not end. If you see `>` instead of your prompt, the shell is waiting for the rest of the line, usually a closing quotation mark. Press Ctrl+C and start again.
:::

Many commands print nothing when they succeed. In the shell, silence usually means "done".

:::quiz
You type `$ echo hi`, copied from a website, and get `$: command not found`. What happened?
- [ ] `echo` is not installed. :: `echo` is part of the shell. The message complains about `$`, not about `echo`.
- [x] You typed the prompt sign as if it were a command. :: The `$` in the book is the prompt. The shell took the first word, `$`, as the name of a command. Type only `echo hi`.
- [ ] You need administrator rights. :: Printing a word needs no special rights, and the message would mention permission.
- [ ] The word needs quotation marks. :: `echo hi` works without them. Quotation marks matter when a name contains spaces.
:::

## Where am I? Folders as rooms {#rooms}

The most frequent error message in this course is `No such file or directory`. Usually the file exists, and the shell is looking in a different folder. If you always know where you are, this error takes ten seconds instead of an hour.

In an adventure game your character is always in one room. You can look around, walk through a door, and pick up only what is in reach. The shell works in the same way: at every moment it is **in one folder**. This is called the **current folder**, or *working directory*.

| In the game | Command | The letters stand for |
|---|---|---|
| Which room am I in? | `pwd` | print working directory |
| What is in this room? | `ls` | list |
| Walk into the room `data` | `cd data` | change directory |
| Go back to the room that contains this one | `cd ..` | `..` means "one level up" |
| Go home | `cd` | with no name, it goes to your home folder |

Let us build a small house to walk in. Start from your home folder: `cd` alone brings you there. `mkdir` makes a folder (*make directory*).

```bash run
cd
mkdir quest
cd quest
mkdir saves maps
pwd
ls
```

You made a folder `quest`, walked in, and made two rooms inside it. `pwd` answers with the address of the room. On your computer it prints the full address, for example `/home/mei/quest`. On this page the home folder is always shortened to `~`.

Walk into a room and look around:

```bash run
cd saves
pwd
ls
cd ..
pwd
```

`ls` printed nothing in `saves`, because the room is empty. That is an answer, not an error.

:::widget fs-rooms Walk through the folders
Press Next. The marker shows where you are after each command. Watch what happens at step 5, when the same command that worked before gives an error.
:::

Where the comparison breaks: in a game, only one character walks around. You can have two terminals open, and each one is in its own folder. A command typed in one window does not move the other.

The address of a file is called a **path**. A path is a list of doors, separated by `/`. There are two ways to give directions:

- `saves/monday.txt` is a **relative path**. It starts from the room you are in: "through the door *saves*, then *monday.txt*".
- `/home/mei/quest/saves/monday.txt` is an **absolute path**. It starts with `/`, the top of the disk, and is the same from every room, but only on Mei's computer.

If you have met vectors, you know this distinction already. A relative path is a displacement: where it leads depends on where you start. An absolute path is a position measured from a fixed origin.

:::quiz
You are in `quest/saves` and want to see what is in `quest/maps`. Which command works?
- [ ] `ls maps` :: This looks for a room `maps` inside `saves`. There is none, so you get "No such file or directory".
- [ ] `cd maps` :: The same problem, and `cd` would walk there instead of looking.
- [x] `ls ../maps` :: Go up to `quest`, then through the door `maps`. You look without moving.
- [ ] `ls /maps` :: A path that starts with `/` begins at the top of the disk, not in `quest`.
:::

## Making, reading and copying files {#files}

Data, programs and results are all files. Before you can compare or save versions, you need to make a file, look into it and copy it. This part is short, and it shows which commands are dangerous.

The save file of our game is a plain text file with one fact per line. The sign `>` sends the output of a command into a file instead of onto the screen.

```bash run
printf 'level 1\ngold 50\nweapon wooden sword\nplace village\n' > saves/monday.txt
cat saves/monday.txt
```

`printf` prints text, and `\n` starts a new line, as in many programming languages. `cat` shows the content of a file. You can also create and edit this file in your editor. It is the same file.

```bash run
cp saves/monday.txt saves/tuesday.txt
ls saves
ls -l saves | wc -l
```

`cp` copies. In the last line, the sign `|` passes the output of `ls` on to `wc -l`, which counts lines. It is like the composition $g(f(x))$ of two functions, written from left to right. `ls -l` prints a first line with a total, so two files give three lines.

| Command | What it does | Be careful |
|---|---|---|
| `cat file` | show the content | use `head file` for a long file |
| `cp old new` | copy | replaces `new` without asking |
| `mv old new` | move or rename | replaces `new` without asking |
| `rm file` | delete | **there is no recycle bin** |
| `command > file` | write the output into a file | replaces the old content |

:::warn Four commands on this list can destroy a file
The shell does what you say, at once, and does not ask "are you sure?". Look at the names twice before you press Enter after `cp`, `mv`, `rm` or `>`. The rest of this page is about a safety net for exactly this.
:::

## Spot the difference: reading a diff {#diff}

A teammate returns your program and writes: "I only corrected a spelling mistake." The program is 300 lines long, and the result is now different. Would you read all 300 lines again? With a diff you read two or three.

You may know the puzzle with two pictures and the question "find the five differences". A **diff** solves this puzzle for two text files. It compares them line by line and prints only what changed.

On Tuesday our character has earned money and found a better weapon. Here is the new file, and both files next to each other:

```bash run
printf 'level 1\ngold 80\nweapon iron sword\nplace village\n' > saves/tuesday.txt
paste saves/monday.txt saves/tuesday.txt
```

With four lines you can see the changes yourself. With four hundred you cannot. Ask `diff`. The option `-u` chooses the layout that Git also uses.

```bash run hide
touch -d "2027-02-22 20:00" saves/monday.txt
touch -d "2027-02-23 20:00" saves/tuesday.txt
```

```bash run fail
diff -u saves/monday.txt saves/tuesday.txt
```

Read it from top to bottom.

| In the diff | Meaning |
|---|---|
| `--- saves/monday.txt` | the **old** file is marked with `-` |
| `+++ saves/tuesday.txt` | the **new** file is marked with `+` |
| `@@ -1,4 +1,4 @@` | this part shows lines 1 to 4 of the old file and lines 1 to 4 of the new one |
| a line that starts with a space | it is the same in both files; it is shown so that you know where you are |
| a line that starts with `-` | it is only in the old file |
| a line that starts with `+` | it is only in the new file |

Now say it in words: *"gold 50" became "gold 80", and the wooden sword became an iron sword. Level and place did not change.*

Three things surprise beginners.

1. **There is no sign for "changed".** A diff knows only "removed" and "added". A changed line appears as one `-` line and one `+` line.
2. **`-` does not mean "bad" or "negative".** It means "this was in the old version". If you exchange the two files, all signs are reversed, just as $a-b$ and $b-a$ have opposite signs.
3. **Neighbouring changes are grouped.** First come all the old lines, then all the new ones. So the partner of `-gold 50` is `+gold 80`, two lines further down.

:::predict What will the diff show if you compare Monday's file with an exact copy of itself?
Nothing at all. No difference, no output. The shell stays silent, and that silence is the answer.

```bash run
cp saves/monday.txt saves/copy.txt
diff -u saves/monday.txt saves/copy.txt
rm saves/copy.txt
```
:::

A diff tells you *what* changed. It never tells you *why*, and it cannot tell you whether the change is right. Here is a change that somebody described as "Earned some gold":

```diff
 level 1
-gold 50
+gold 80
-weapon iron sword
 place village
```

The gold is there, as announced. But the weapon has disappeared, and nobody mentioned it. This is why you read **every** line that starts with `+` or `-`, not only the one you expect.

:::quiz
A diff shows only these marked lines: `-gold 80` and `+gold 800`. What happened?
- [ ] 800 gold was added to 80, so there is now 880. :: The signs do not calculate. They say which line is old and which one is new.
- [x] The line "gold 80" was replaced by the line "gold 800". :: One removed line and one added line at the same place are a change. Whether 800 is right or a typing mistake, the diff cannot tell you.
- [ ] 80 gold was lost and 800 found. :: The diff compares two texts. It knows nothing about the events between them.
- [ ] Two lines were added. :: Only the line with `+` is new. The line with `-` is from the old file.
:::

:::quiz
What does a line that starts with a space mean in a diff?
- [ ] The line was deleted. :: Deleted lines start with `-`.
- [ ] The line is empty. :: An empty line can be shown too, but the space at the start says something else.
- [x] The line is the same in both versions and is shown for orientation. :: It is called context. It helps you to find the place in the file.
- [ ] The line has an error. :: A diff does not judge the content.
:::

## Git: a save system for your project {#git}

It is 11 pm, and the assignment is due at midnight. Your program worked an hour ago. Since then you have changed something in five places, and now it does not run. How do you get back to the version that worked?

In a long game you save before a difficult fight. If the fight goes badly, you go back to the save and try again. Without a save, you start from the beginning.

Without Git, many people save a project like this:

```text
report.docx   report2.docx   report_final.docx   report_final_REALLY.docx
```

After a month nobody knows which file is the right one, what is different between them, or why there are four.

**Git** is a save system for a whole folder. One save is called a **commit**. Every commit keeps the state of all the files you chose, the time, your name, and a short message. You can compare any two saves with a diff, and you can go back.

| In the game | In Git | Where the comparison breaks |
|---|---|---|
| the save system | **Git** | Many games save automatically. Git never does. You decide when. |
| a save point | a **commit** | A new save does not replace the old one. All of them stay. |
| the name of the save, "before the dragon" | the **commit message** | The message is for other people too, so it says *why*. |
| the number of the save slot | the **hash**, for example `3f9a2c1` | It is not 1, 2, 3. It is computed from the content. |
| choosing what to save | `git add` | A game saves everything. In Git you first choose the files. |
| the list of saved games | `git log` | |
| the folder where the game keeps its saves | the **repository**, in a hidden folder `.git` | Do not edit it by hand. |

Git needs to know your name once per computer. If you have not done it on the set-up page, do it now, with your own name and address:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

## Your first save, step by step {#save}

We now keep one file, `hero.txt`, and let Git remember the past. Clean up the old copies first.

```bash run
rm -r saves
printf 'level 1\ngold 50\nweapon wooden sword\nplace village\n' > hero.txt
ls
```

**Step 1. Switch on the save system** in this folder. You do this once per project.

```bash run
git init -b main
```

`-b main` gives the main line of saves the name `main`.

**Step 2. Ask Git what it sees.** You can ask this at any time. It changes nothing.

```bash run
git status
```

`hero.txt` is **untracked**. Git sees the file, and it is not in any save yet. The empty folder `maps` is not mentioned, because Git keeps files, not empty folders.

**Step 3. Choose what goes into the save.** Think of packing a box before you close it. In Git, the box is called the **staging area**.

```bash run
git add hero.txt
git status --short
```

`A` means *added to the box*. Nothing is saved yet.

**Step 4. Close the box and write a label on it.** This is the commit.

```bash run
git commit -m "Start the journey in the village"
git log --oneline
```

The code at the start of the last line is the beginning of the hash, the number of this save. If you leave out `-m "..."`, Git opens a text editor and waits for a message. That surprises many people. Always use `-m`.

:::key The rhythm of working with Git
**Change** something. **Look** with `git status` and `git diff`. **Choose** with `git add`. **Save** with `git commit -m "why"`. Then start again. Four small steps, many times a day.
:::

:::widget fs-saves Compare two saves
Choose an older and a newer save. The figure shows the diff between them. Then exchange the two and see what happens to the signs.
:::

:::quiz
You changed `hero.txt` and ran `git add hero.txt`. The computer shuts down before you commit. Do you have a save?
- [ ] Yes, `git add` saves the file. :: `git add` puts the file in the box. The save is made when you close the box with `git commit`.
- [x] No. The file was chosen for the next save, but there is no commit yet. :: The staging area is a preparation. `git log` would show no new line.
- [ ] Yes, Git saves automatically every few minutes. :: Git never saves by itself. This is the biggest difference from many games.
- [ ] No, and all earlier commits are lost as well. :: Earlier commits are stored in `.git` and are not affected.
:::

## Play on, compare, go back {#back}

Saves are useful only if you can compare them and load them. This part answers the 11 pm question.

Play one more round: more gold, a better sword. In your own folder, change the two lines in your editor. Here a command does the same.

```bash run
printf 'level 1\ngold 80\nweapon iron sword\nplace village\n' > hero.txt
git diff
```

This is the diff that you already know. You did not need a second file, because Git compares your folder with what it has stored. Two lines at the top are new. You can skip them. `a/hero.txt` is the old version and `b/hero.txt` the new one.

You have read every line, and every change was intended. Save it.

```bash run
git add hero.txt
git commit -q -m "Buy an iron sword before leaving the village"
git log --oneline
```

`-q` means *quiet*: do the same and print less. The newest save is at the top.

**You break something and have not saved it.** Somebody empties the file by accident:

```bash run
echo "oops" > hero.txt
cat hero.txt
git restore hero.txt
cat hero.txt
```

`git restore hero.txt` brings back the version you stored last. This is "load the last save". Like loading a game, it has a price: everything you did in that file since then is gone, and Git cannot bring it back.

**You saved something that turns out to be a mistake.** Suppose the character sells the sword, and you regret it.

```bash run
printf 'level 1\ngold 110\nplace village\n' > hero.txt
git add hero.txt
git commit -q -m "Sell the sword"
git revert --no-edit HEAD
cat hero.txt
git log --oneline
```

`HEAD` is Git's word for "the save I am at now". `git revert` makes a **new** save which does the opposite of the bad one: what was removed is added, and what was added is removed. Here the comparison with a game breaks. Time does not go back. The history now has four saves, and the mistake and its correction are both visible. This is what you want when other people may already have copied your work.

| Situation | Command |
|---|---|
| I broke a file and have not saved it | `git restore file` |
| I saved something wrong | `git revert <hash>`, or `HEAD` for the last save |
| I only want to look at an old version | `git show <hash>:hero.txt` |

:::quiz
You spent an hour on `hero.txt` without a commit. Now the last line has a typing mistake. You run `git restore hero.txt`. What happens?
- [ ] Only the typing mistake is corrected. :: Git does not know which of your changes is the mistake.
- [x] The whole hour of work in that file is lost. :: `git restore` loads the last stored version. Everything after it disappears. Correct the line in your editor, or commit first.
- [ ] Nothing, because there was no commit. :: The command does not need a new commit. It uses the older one.
- [ ] Git asks you which lines to keep. :: This command does not ask.
:::

:::exercise Your own round
Continue in `quest`. The character reaches level 2 and moves from the village to the forest. Make the change in your editor, look at the diff, and save it. Then answer from Git, without opening the file: which lines changed in the last save?
---solution---
```bash run
printf 'level 2\ngold 80\nweapon iron sword\nplace forest\n' > hero.txt
git diff
git add hero.txt
git commit -q -m "Reach level 2 and enter the forest"
git show --stat --oneline HEAD
```

The diff has two removed lines and two added lines: `level` and `place`. `git show HEAD` prints the last save with its diff. With `--stat` you get the short form: one file, two insertions, two deletions. If your diff shows more, your editor changed something else, for example a line ending. It is good that you looked.
:::

## Two routes, and a place to share {#share}

So far you have one line of saves and one computer. Two wishes come soon: to try a risky idea without losing the version that works, and to work with other people without sending files by email.

The forest has two paths. You would like to try the dangerous one without risking your good save. In a game you would copy the save and play on in the copy. In Git this is a **branch**: a second line of saves that starts from the same point.

```bash run
git switch -c dark-path
echo "a bridge behind the old tree" > map.txt
git add map.txt
git commit -q -m "Find a bridge on the dark path"
ls
git switch main
ls
```

`git switch -c` creates the branch and moves you onto it. On `dark-path` there is a file `map.txt`. Back on `main` it is not there. It is not lost. It belongs to the other route.

The dangerous path was a success, so bring its result into the main route. This is a **merge**.

```bash run
git merge dark-path
ls
git log --oneline | head -n 3
```

No game can do this: two routes become one again, with the results of both. If both routes had changed the *same line* in different ways, Git would stop and ask you which version you want. This is called a **conflict**. It is a question, not an accident, and [week 1](week1.html#branches) shows how to answer it.

So far everything is on your own computer. **GitHub** is a website which keeps a copy of your repository, like cloud storage for saved games that your team can also open. Three commands connect the two:

| Command | Meaning |
|---|---|
| `git push` | send my new saves to GitHub |
| `git pull` | get the new saves of the others |
| `git clone <address>` | get the whole project, with all its saves, for the first time |

Cloud saves of a game are synchronised without your help. GitHub is not. What you did not commit **and** push is not there.

:::quiz
You committed your work on your laptop at home. At the university you open the project page on GitHub, and the new commit is missing. Why?
- [ ] GitHub needs a day to update. :: The page changes a moment after new commits arrive.
- [ ] The commit was deleted. :: It is still in the repository on your laptop.
- [x] You did not run `git push`. :: A commit is stored on your computer only. `git push` sends it to GitHub.
- [ ] A commit can be seen only by its author. :: Everyone who has access to the repository can see it, once it has been pushed.
:::

## When the computer says no {#errors}

Everybody who works with these tools sees error messages every day. The difference between a beginner and an experienced user is that the experienced user reads them.

An error message is not a punishment. It is the most precise information you can get. Read the **last line** first, find the file name or the command in it, and compare it with this table.

| Message | What it usually means | What to do |
|---|---|---|
| `command not found` | a typing mistake, or the program is not installed | check the first word; you may have typed `$` too |
| `No such file or directory` | you are in another room than you think, or the name is wrong | `pwd`, then `ls` |
| `Is a directory` | you gave a folder where a file was expected | add the file name |
| `not a git repository` | this folder has no save system | go to the project folder with `cd` |
| `nothing to commit, working tree clean` | everything is already saved | nothing, this is good news |
| `no changes added to commit` | you changed files but did not choose any | `git add` first |
| `Please tell me who you are` | Git does not know your name yet | the two `git config` lines above |
| the screen is full and there is no prompt | a reader for long texts is open | press `q` |

Produce two of these errors on purpose, so that you recognise them later.

```bash run fail
cat heroo.txt
```

```bash run fail
cd maps/castle
```

:::quiz
You type `cat hero.txt` and get `No such file or directory`. This morning the same command worked. What do you do first?
- [ ] Write the file again. :: The old file probably still exists in another folder. Now you would have two.
- [ ] Install Git again. :: Git has nothing to do with `cat`, and nothing is broken.
- [ ] Use `git restore hero.txt`. :: If you are in the wrong folder, this gives another error. Find out where you are first.
- [x] Run `pwd` and `ls` to see where you are and what is here. :: In most cases the file is where it was, and you are in a different room.
:::

When you ask somebody for help, send three things: the command, the whole message, and the output of `pwd`. With these, most problems can be solved in a minute.

:::exercise Read the situation
A friend sends you this and writes "Git is broken". What happened, and what should they type?

```text
mei@laptop:~$ git status
fatal: not a git repository (or any of the parent directories): .git
mei@laptop:~$ ls
Desktop  Documents  quest
```
---solution---
Git is not broken. The prompt shows `~`, so your friend is in the home folder. The save system was switched on in `quest`, and it works only in that folder and the rooms inside it.

```text
cd quest
git status
```

The friend sent the command, the message and enough of the prompt to see the place. That was a good question, even if the diagnosis was wrong.
:::

:::exercise Which save do you want back?
The log of a project looks like this, newest first:

```text
c71e0d2 Tidy up the notes
9ab40f3 Delete the maps that nobody uses
51d2e88 Add the map of the castle
0f3a6b7 Start the journey
```

The map of the castle was needed after all. Your team has already copied these saves. Which command repairs the project, and how many saves are in the log afterwards?
---solution---
`git revert 9ab40f3`. It makes a new save that does the opposite of "Delete the maps", so the maps come back. The later save `c71e0d2` stays. Afterwards the log has **five** saves. Nothing was removed from the history, so the copies of your team still fit.

`git restore` would not help here. It repairs changes that are not yet saved.
:::

You now have what you need for [week 1](week1.html), where the same commands work on a real data project.

## All words on one page {#words ref}

| You want to | Type |
|---|---|
| know where you are | `pwd` |
| look around | `ls`, with details `ls -l`, with hidden files `ls -a` |
| go somewhere | `cd folder`, up `cd ..`, home `cd` |
| make a folder | `mkdir name` |
| read a file | `cat file`, only the beginning `head file` |
| compare two files | `diff -u old new` |
| switch on Git in a folder | `git init -b main` |
| ask what has changed | `git status`, `git diff` |
| choose for the next save | `git add file` |
| save | `git commit -m "why"` |
| see all saves | `git log --oneline` |
| load the last stored version of a file | `git restore file` |
| undo a save with a new one | `git revert <hash>` |
| try another route | `git switch -c name`, then `git merge name` |

:::cards
- terminal :: the window in which you type commands
- shell :: the program that reads a line, runs it and prints the answer; ours is Bash
- prompt :: the text that says the shell is ready; do not type its `$`
- current folder :: the one folder the shell is in now; `pwd` shows it
- relative path :: directions from the current folder, such as `saves/monday.txt`
- absolute path :: an address from the top of the disk; it starts with `/`
- diff :: a list of the lines that differ between two versions
- `-` and `+` in a diff :: only in the old version, only in the new version
- Git :: a save system for a folder; it never saves by itself
- commit :: one save, with a message; old saves are kept
- staging area :: the box you pack with `git add` before you commit
- hash :: the identifier of a commit, computed from its content and history
- `HEAD` :: the commit you are at now
- branch :: a second line of commits that starts from the same point
- merge :: bring the results of two branches together
- GitHub :: a website that keeps a copy of a repository; send commits with `git push`
:::
