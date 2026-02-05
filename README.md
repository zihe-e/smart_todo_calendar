# Smart TO DO Calendar

## Overview
Smart TO DO Calendar is a desktop task management application built with Python. It helps users organize their tasks efficiently with a calendar view, task priority, repetition, and category management. The UI is clean and user-friendly, using `tkinter`, `tkcalendar`, and `customtkinter`.

## Features
- **Calendar View**: See all tasks on a monthly calendar. The current day is highlighted, and the number of tasks per day is visually indicated with color-coded dots based on priority.
- **Add Task**: Add tasks with a Title, Description, Priority (High, Medium, Low), Repeat (None, Weekly, Monthly), and multiple Types (Work, School, Study, Personal, Hobby, Japanese, Dev, Others). The Add Task window appears at the center and supports smooth UI interaction.
- **Task List**: View tasks for the selected day. Tasks show their completion status and priority color. Double-click a task to mark it complete/incomplete.
- **Today's Tasks**: Quick access to tasks due today in a dedicated panel.
- **Statistics**: Real-time task statistics with a pie chart showing completed and pending tasks.
- **Search and Filter**: Search tasks by keywords and filter them as needed.
- **Smooth UI**: All buttons and frames have rounded corners, uniform sizes, and a clean layout.

## Technologies Used
- Python 3.10+
- `tkinter` for GUI
- `customtkinter` for modern button and frame styling
- `tkcalendar` for calendar component
- `matplotlib` for pie chart statistics
- JSON file (`tasks.json`) for data storage

## Installation
1. Install Python 3.10 or later.
2. Install dependencies:
pip install customtkinter tkcalendar matplotlib
3. Run the application:
python smart_todo_calendar.py

## File Structure
SmartToDoCalendar/
├── smart_todo_calendar.py # Main application
├── tasks.json # Task data storage
└── README.md # Project description

## License
MIT License
