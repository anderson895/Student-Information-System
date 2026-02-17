# Gen. Tomas Mascardo NHS — Student Management System

Pure Python + Tkinter + SQLite. No pip installs needed.

## Run
    python student_management.py

## Login
    Username: admin
    Password: admin123

## All Features

### LOGIN
- Username/password authentication
- Show/hide password toggle
- Enter key support

### DASHBOARD
- Live date & time card
- Today's enrollees count
- Total enrolled / archived cards
- Male / Female / Per-grade mini cards
- Grade 8 student table preview
- Export Grade 8 list to CSV

### ENROLLED STUDENTS
- Full student table with all fields
- Filter by Grade Level
- Filter by Section
- Real-time search (name, LRN, email, section)
- Column sorting (click headers)
- Add Student button
- Double-click row → Edit dialog
- Export filtered list to CSV
- Row count display

### ARCHIVED STUDENTS
- View all archived students
- Search archived records
- Double-click → Restore to Enrolled OR Delete permanently
- Export archived list to CSV

### STATISTICS
- Summary cards (enrolled, archived, male, female)
- Per-grade breakdown cards
- Interactive bar chart (resizes with window)
- Enrollment by type (OLD/NEW/TRANSFEREE)
- Export full report to CSV

### USER ACCOUNTS
- View all system users
- Add new user (username, password, full name, role)
- Double-click → Edit user (update password optional)
- Delete user (cannot delete own account)
- Roles: admin, teacher, registrar

### SUGGESTIONS / IDEAS
- Submit suggestions with text area
- View submitted suggestions list (scrollable)
- Delete individual suggestions
- Timestamp per submission

### ADD/EDIT STUDENT DIALOG (2-tab form)
Tab 1 — Basic Info:
  LRN, Full Name, Gender, Email, Grade Level,
  Section, Strand, Type (OLD/NEW/TRANSFEREE), Status

Tab 2 — More Details:
  Birthdate, Address, Guardian, Contact No., Remarks

- Validation: required fields, LRN minimum length
- Duplicate LRN detection
- Archive button on Edit dialog
- Auto-timestamps date enrolled

### GENERAL
- Green school-themed sidebar
- Active nav item highlighting
- Sidebar sub-navigation links
- Logout with confirmation
- Sortable table columns
- CSV export with file dialog
