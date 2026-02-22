# Twinthread Datapoint Extractor - User Guide

## Updates
The script now supports:
- **Flexible Time Selection**: "Last N Hours" or specific date/time range.
- **Frequency Selection**: Control data granularity (e.g., 1 minute, 1 hour) to manage file size.

## Step-by-Step Guide

1.  **Run the Script**:
    Open your terminal (PowerShell or CMD) and navigate to the folder:
    ```powershell
    cd c:\Users\sesa461947\.gemini\antigravity\scratch\twinthread_project
    python extract_datapoints.py
    ```

2.  **Authentication**:
    - Enter your **Username** (or press Enter for default).
    - Enter your **Password**.

3.  **Asset Selection**:
    - Follow the prompts to filter assets by **Site**, **Building**, **Data Hall**, etc.
    - You can select multiple items (comma-separated), `all`, or skip filters.

4.  **Property Selection**:
    - Select the specific datapoints (properties) you want to extract from the list.

5.  **Time Selection**:
    The script will ask:
    ```text
    --- Time Selection ---
    1. Last N Hours
    2. Specific Date/Time Range
    Select option (1 or 2, default 1):
    ```

    *   **Option 1: Last N Hours**
        - Enter `1` (or press Enter).
        - Enter the number of hours (e.g., `1` for last hour, `24` for last day).

    *   **Option 2: Specific Date/Time Range**
        - Enter `2`.
        - **Start Time**: `YYYY-MM-DD HH:MM` (e.g., `2025-11-24 08:00`).
        - **End Time**: `YYYY-MM-DD HH:MM` (or press Enter for "Now").

6.  **Frequency Selection (NEW)**:
    Control the density of data points to optimize file size.
    ```text
    --- Frequency Selection ---
    1. Raw (Default, MaxPoints=5000)
    2. 1 Minute
    3. 15 Minutes
    4. 1 Hour
    5. Custom (Enter number of points)
    ```
    - **Raw**: Maximum detail (default).
    - **1 Minute / 15 Minutes / 1 Hour**: Automatically calculates points for these intervals.
    - **Custom**: Manually specify the number of data points.

7.  **Extraction**:
    - The script will fetch the data and save it to a CSV file (e.g., `datapoints_20251125_143000.csv`).
