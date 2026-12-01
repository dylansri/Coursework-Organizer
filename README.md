# Coursework Organizer

A Python program to keep track of coursework. Made with Tkinter, so it doesn't need any extra installs.

![Screenshot](screenshot.png)

## How to run

```
python coursework_organizer.py
```

(Use `python3` on Mac/Linux. On Linux you might need `sudo apt install python3-tk` first.)

Everything is saved to `coursework.json` in the same folder.

## How to use it

- Fill in the form on the left and click **Add**.
- Click something in the list to load it into the form. Change it, then click **Save Changes**.
- Use **Search**, **Show** and **Sort by** to organize the list.
- **Mark Done**, **Delete** and **Clear Completed** are under the list.
- Red = overdue, yellow = due in the next 3 days, green = done.

## Tests

```
python -m unittest test_organizer.py
```
