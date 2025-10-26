import tkinter as tk
import csv

class GridApp:
    def __init__(self, root):
        self.root = root
        self.root.title("8x8 Button Grid")

        self.saved_grids = []
        self.current_index = -1
        self.is_preview_mode = False

        # --- Create a frame for the 8x8 grid ---
        self.grid_frame = tk.Frame(root)
        self.grid_frame.grid(row=0, column=0, columnspan=8, pady=5)

        # --- 8x8 grid of buttons inside the frame ---
        self.buttons = []
        for i in range(8):
            row = []
            for j in range(8):
                btn = tk.Button(self.grid_frame, width=3, height=2, bg="grey",
                                command=lambda x=i, y=j: self.toggle_button(x, y))
                btn.grid(row=i, column=j, padx=1, pady=1)
                row.append(btn)
            self.buttons.append(row)

        # --- Control buttons and labels below the grid ---
        # Removed Digitise button as per request
        # self.button_digitise = tk.Button(root, text="Digitise", command=self.digitise)
        # self.button_digitise.grid(row=1, column=0, columnspan=8, pady=10)

        # Change Clear File to Delete Frame
        self.button_clear = tk.Button(root, text="Delete Frame", command=self.delete_frame)
        self.button_clear.grid(row=2, column=0, columnspan=8, pady=5)

        self.label_index = tk.Label(root, text="Grid: 0/0")
        self.label_index.grid(row=3, column=0, columnspan=4, pady=5, sticky="w")

        # Preview mode indicator
        self.label_preview = tk.Label(root, text="", fg="red", font=("Arial", 10, "bold"))
        self.label_preview.grid(row=3, column=4, columnspan=4, pady=5, sticky="e")

        # Navigation and delete buttons
        self.button_prev = tk.Button(root, text="Previous", command=self.show_prev_grid)
        self.button_prev.grid(row=4, column=1, pady=5)

        self.button_next = tk.Button(root, text="Next", command=self.show_next_grid)
        self.button_next.grid(row=4, column=2, pady=5)

        self.button_delete = tk.Button(root, text="Delete Current", command=self.delete_current_grid, 
                                     bg="red", fg="white", state="disabled")
        self.button_delete.grid(row=4, column=4, pady=5)

        self.button_exit_preview = tk.Button(root, text="Exit Preview", command=self.exit_preview_mode,
                                           state="disabled")
        self.button_exit_preview.grid(row=4, column=5, pady=5)

        self.textbox_output = tk.Text(root, height=5, width=40)
        self.textbox_output.grid(row=5, column=0, columnspan=8, pady=10)
        self.textbox_output.insert("1.0", "Output will appear here...")
        self.textbox_output.config(state="disabled")

        self.load_existing_data()

    def set_output_text(self, grid):
        """Update the bottom text area with the given flat grid list of 0s and 1s."""
        self.textbox_output.config(state="normal")
        self.textbox_output.delete("1.0", "end")
        self.textbox_output.insert("1.0", str(grid))
        self.textbox_output.config(state="disabled")

    def get_flat_grid_from_buttons(self):
        """Return the current 8x8 buttons as a flat list of 64 ints (0/1)."""
        return [1 if btn["bg"] == "green" else 0 for row in self.buttons for btn in row]

    def toggle_button(self, x, y):
        # Only allow toggling if not in preview mode
        if not self.is_preview_mode:
            btn = self.buttons[x][y]
            new_color = "green" if btn["bg"] == "grey" else "grey"
            btn.config(bg=new_color)
            
            # Update the output text area whenever a button is toggled
            self.set_output_text(self.get_flat_grid_from_buttons())

    def clear_grid(self):
        for row in self.buttons:
            for btn in row:
                btn.config(bg="grey")

    def update_grid_display(self):
        total_grids = len(self.saved_grids)
        current_grid = self.current_index + 1 if total_grids > 0 else 1
        total_grids = max(total_grids, 1)
        self.label_index.config(text=f"Grid: {current_grid}/{total_grids}")
        
        # Update button states based on preview mode and available grids
        has_grids = total_grids > 0
        self.button_prev.config(state="normal" if has_grids and self.current_index > 0 else "disabled")
        # Always allow Next; when at last frame it will digitise current and create a new frame
        self.button_next.config(state="normal")
        self.button_delete.config(state="normal" if self.is_preview_mode and has_grids else "disabled")
        self.button_exit_preview.config(state="normal" if self.is_preview_mode else "disabled")

    def show_prev_grid(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.load_grid(self.saved_grids[self.current_index])
            self.update_grid_display()

    def show_next_grid(self):
        if self.current_index < len(self.saved_grids) - 1:
            self.current_index += 1
            self.load_grid(self.saved_grids[self.current_index])
        else:
            # At the last frame: digitise (save) the current frame, then create a new empty frame
            current_row = self.get_flat_grid_from_buttons()
            if 0 <= self.current_index < len(self.saved_grids):
                self.saved_grids[self.current_index] = current_row
            else:
                # No frames yet, start with this row
                self.saved_grids.append(current_row)
                self.current_index = len(self.saved_grids) - 1
            # Persist current frames to CSV
            self.rewrite_csv_file()
            # Now create a new empty frame and append to memory and CSV
            new_grid = [0] * 64
            self.saved_grids.append(new_grid)
            try:
                with open("output.csv", "a", newline="") as file:
                    writer = csv.writer(file)
                    writer.writerow(new_grid)
            except Exception as e:
                print(f"Error writing new frame to CSV: {e}")
            self.current_index += 1
            self.load_grid(new_grid)
        self.update_grid_display()

    def enter_preview_mode(self):
        self.is_preview_mode = True
        self.label_preview.config(text="PREVIEW MODE")
        self.update_grid_display()

    def exit_preview_mode(self):
        self.is_preview_mode = False
        self.label_preview.config(text="")
        self.clear_grid()
        # Reflect the cleared grid in the output text area
        self.set_output_text([0] * 64)
        if len(self.saved_grids) > 0:
            self.current_index = len(self.saved_grids) - 1
        self.update_grid_display()

    def delete_frame(self):
        """Delete the current frame and move to the previous frame. If none, stay at frame 0 with an empty frame."""
        # No frames yet: ensure an empty frame exists at index 0
        if len(self.saved_grids) == 0:
            self.saved_grids = [[0] * 64]
            self.current_index = 0
            self.load_grid(self.saved_grids[self.current_index])
            self.rewrite_csv_file()
            self.update_grid_display()
            return

        if self.current_index == 0:
            # Deleting first frame: replace it with an empty frame and keep index at 0
            del self.saved_grids[0]
            self.saved_grids.insert(0, [0] * 64)
            self.current_index = 0
        else:
            # Delete current and go back to previous frame
            del self.saved_grids[self.current_index]
            self.current_index -= 1

        # If after deletion there are no frames (edge case), create an empty one at index 0
        if len(self.saved_grids) == 0:
            self.saved_grids = [[0] * 64]
            self.current_index = 0

        # Persist updated frames and update UI
        self.rewrite_csv_file()
        self.load_grid(self.saved_grids[self.current_index])
        self.update_grid_display()

    def delete_current_grid(self):
        if self.is_preview_mode and 0 <= self.current_index < len(self.saved_grids):
            # Remove from memory
            del self.saved_grids[self.current_index]
            
            # Rewrite the CSV file
            self.rewrite_csv_file()
            
            # Adjust current index
            if self.current_index >= len(self.saved_grids):
                self.current_index = len(self.saved_grids) - 1
            
            # Show next grid or exit preview if no grids left
            if len(self.saved_grids) == 0:
                self.exit_preview_mode()
            else:
                self.load_grid(self.saved_grids[self.current_index])
            
            self.update_grid_display()

    def rewrite_csv_file(self):
        """Rewrite the CSV file with the current saved grids"""
        with open("output.csv", "w", newline="") as file:
            writer = csv.writer(file)
            for grid in self.saved_grids:
                writer.writerow(grid)

    def load_existing_data(self):
        """Load existing data from CSV file on startup"""
        try:
            with open("output.csv", "r", newline="") as file:
                reader = csv.reader(file)
                for row in reader:
                    if row:  # Skip empty rows
                        grid = [int(cell) for cell in row]
                        if len(grid) == 64:  # Ensure it's a valid 8x8 grid
                            self.saved_grids.append(grid)
            
            if self.saved_grids:
                self.current_index = 0
                self.load_grid(self.saved_grids[self.current_index])
            else:
                # Initialize with a single empty frame without advancing
                self.saved_grids = [[0] * 64]
                self.current_index = 0
                self.load_grid(self.saved_grids[self.current_index])
            
            self.update_grid_display()
        except FileNotFoundError:
            # File doesn't exist yet, initialize with a single empty frame
            self.saved_grids = [[0] * 64]
            self.current_index = 0
            self.load_grid(self.saved_grids[self.current_index])
            self.update_grid_display()
        except Exception as e:
            print(f"Error loading existing data: {e}")

    def load_grid(self, grid):
        for i, row in enumerate(self.buttons):
            for j, btn in enumerate(row):
                color = "green" if grid[i * 8 + j] == 1 else "grey"
                btn.config(bg=color)
        # Ensure text area always shows the current frame
        self.set_output_text(grid)

# --- Main window ---
root = tk.Tk()
app = GridApp(root)
root.mainloop()
