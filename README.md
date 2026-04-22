# Org Planner

An interactive, self-serve organizational chart tool built with Streamlit. Designed to empower management in optimizing organizational structure through drag-and-drop planning with real-time span of control and headcount metrics.

![Python](https://img.shields.io/badge/python-3.12%2B-blue) ![Streamlit](https://img.shields.io/badge/streamlit-latest-red) ![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **Interactive Org Chart** — Visualize your organization as a hierarchical tree
- **Drag & Drop Reorganization** — Move employees to new managers instantly
- **Real-Time Metrics** — Span of control and headcount update as you make changes
- **Span of Control Color Coding** — Quickly identify under- and over-spanned managers
- **Filter by Name** — Search and focus on specific employees or subtrees
- **Toggle IC Visibility** — Show or hide individual contributors for a cleaner view
- **Export Options** — Download the org chart as a PNG image or the updated structure as a CSV

## Demo

Upload the included synthetic dataset (`data/synthetic_data.csv`) for a quick test run without any real employee data.

## Installation

### Prerequisites

- Python 3.12 or higher
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/kamal-manick/org-planner.git
cd orgchart

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the app
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:6747`.

## Usage

### Input Data Format

Prepare a CSV file with the following three columns:

| Column | Description |
|--------|-------------|
| `user_name` | Unique identifier for each employee (e.g., employee ID or username) |
| `name` | Display name shown on the org chart |
| `manager` | The `user_name` of this employee's direct manager (leave blank for the root/top-level) |

**Example:**

```csv
user_name,name,manager
jsmith,Jane Smith,
bwilson,Bob Wilson,Jane Smith
ataylor,Alice Taylor,Jane Smith
mdavis,Mark Davis,Bob Wilson
```

A sample dataset is available at `data/synthetic_data.csv` for quick testing.

### Workflow

1. **Upload** your CSV file using the file uploader on the left sidebar.
2. **Explore** the org chart — managers are displayed at the top with direct and indirect reports nested below.
3. **Reorganize** by dragging an employee card and dropping it onto a new manager.
4. **Monitor** span of control and headcount metrics as they update in real time.
5. **Filter** the chart by typing a name in the search box.
6. **Export** your updated org chart as a PNG or download the revised data as a CSV.

### Span of Control Color Legend

| Color | Span | Interpretation |
|-------|------|----------------|
| Red | < 6 direct reports | Under-spanned |
| Green (gradient) | 6 – 14 direct reports | Optimal range |
| Yellow | > 14 direct reports | Over-spanned |

## Project Structure

```
orgchart/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── data/
│   ├── synthetic_data.csv  # Sample dataset for testing
│   └── synthesize_data.ipynb  # Notebook used to generate synthetic data
└── .streamlit/
    └── config.toml         # Streamlit server configuration
```

## Contributing

Contributions are welcome! Please open an issue to discuss a proposed change before submitting a pull request.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
