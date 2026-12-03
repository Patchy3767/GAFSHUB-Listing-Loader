#TODO Allow custom order of sections within generated listing

import csv
import json
import os
from pathlib import Path
from tkinter import Entry, filedialog, Listbox, messagebox, scrolledtext, SINGLE, Text, Tk, ttk

default_config_path = ""
default_csv_path = ""
default_timestamp_url = "Your timestamp url"
default_general_desc = "All products are used unless explicitly stated. Feel free to ask for more pictures before purchasing."
default_shipping_info = "Price includes shipping."
default_disclaimer = "Payments via PayPal F&F or Zelle only. Dibs takes priority but 30 minutes with no response and it goes to the next person. No payment, no holding.\nThanks for looking!"
default_category_order = ["Accessories", "Magazines", "Pistol", "Rifle", "Shotgun"]

csv_headers = ["Category", "Brand", "Item", "Price", "Original Price" "Quantity", "Description"]

script_dir = Path(__file__).resolve().parent

class ProductListingGenerator:
    def __init__(self, window):
        #Create main window
        self.window = root
        self.window.title("GAFSHUB Listing Generator")
        self.window.geometry("1000x750")
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)
        
        # Store parsed products
        self.all_products = {}
        self.category_order = []
        self.config_category_order = []
        
        # Set padding values
        frame_pad = "15"
        grid_padx = "5"
        grid_pady = "5"
        
        # Create main frame with padding
        main_frame = ttk.Frame(window, padding=frame_pad)
        main_frame.grid(row=0, column=0, sticky="NSEW")

                
        # CSV File Selection Row
        row = 0
        ttk.Label(main_frame, text="CSV File:").grid(row=row, column=0, padx=grid_padx, pady=grid_pady, sticky="w")
        self.csv_filepath = Entry(main_frame, width=60)
        self.csv_filepath.grid(row=row, column=1, padx=grid_padx, pady=grid_pady, sticky="ew")
        ttk.Button(main_frame, text="Create Listing Template", command=self.create_csv).grid(row=row, column=2, padx=grid_padx, pady=grid_pady, sticky="ew")
        ttk.Button(main_frame, text="Load CSV File", command=self.open_csv).grid(row=row, column=3, padx=grid_padx, pady=grid_pady, sticky="ew")
        
        '''
        # Timestamp URL
        row += 1
        ttk.Label(main_frame, text="Timestamp URL:").grid(row=row, column=0, padx=grid_padx, pady=grid_pady, sticky="w")
        self.timestamp_url = Entry(main_frame, width=60)
        self.timestamp_url.grid(row=row, column=1, columnspan=2, padx=5, pady=5, sticky="ew")
        ttk.Button(main_frame, text="Reset URL", command=self.reset_url).grid(row=row, column=3, pady=5)
        '''
        
        # General Description Row
        row += 1
        ttk.Label(main_frame, text="General Description:").grid(row=row, column=0, padx=grid_padx, pady=grid_pady, sticky="w")
        self.general_desc = Text(main_frame, height=3, width=60)
        self.general_desc.grid(row=row, column=1, columnspan=2, padx=grid_padx, pady=grid_pady, sticky="ew")
        ttk.Button(main_frame, text="Reset Description", command=self.reset_description).grid(row=row, column=3, padx=grid_padx, pady=grid_pady, sticky="ew")
        
        # Shipping Info Row
        row += 1
        ttk.Label(main_frame, text="Shipping Info:").grid(row=row, column=0, padx=grid_padx, pady=grid_pady, sticky="w")
        self.shipping_info = Text(main_frame, height=3, width=60)
        self.shipping_info.grid(row=row, column=1, columnspan=2, padx=grid_padx, pady=grid_pady, sticky="ew")
        ttk.Button(main_frame, text="Reset Shipping Info", command=self.reset_shipping).grid(row=row, column=3, padx=grid_padx, pady=grid_pady, sticky="ew")
        
        # Disclaimer Row
        row += 1
        ttk.Label(main_frame, text="Disclaimer:").grid(row=row, column=0, padx=grid_padx, pady=grid_pady, sticky="w")
        self.disclaimer = Text(main_frame, height=5, width=60)
        self.disclaimer.grid(row=row, column=1, columnspan=2, padx=grid_padx, pady=grid_pady, sticky="ew")
        ttk.Button(main_frame, text="Reset Disclaimer", command=self.reset_disclaimer).grid(row=row, column=3, padx=grid_padx, pady=grid_pady, sticky="ew")
        
        # Category Ordering Section Row
        row += 1
        ttk.Label(main_frame, text="Category Order:").grid(row=row, column=0, padx=grid_padx, pady=grid_pady, sticky="w")
        
        category_frame = ttk.Frame(main_frame)
        category_frame.grid(row=row, column=1, columnspan=2, padx=grid_padx, pady=grid_pady, sticky="ew")        
        self.category_listbox = Listbox(category_frame, height=8, selectmode=SINGLE)
        self.category_listbox.pack(side="left", fill="both", expand=True)
        category_scroll = ttk.Scrollbar(category_frame, orient="vertical", command=self.category_listbox.yview)
        category_scroll.pack(side="left", fill="y")
        self.category_listbox.config(yscrollcommand=category_scroll.set)
        
        category_buttons_frame = ttk.Frame(main_frame)
        category_buttons_frame.grid(row=row, column=3, padx=grid_padx, pady=grid_pady, sticky="nsew")

        ttk.Button(category_buttons_frame, text="Category Up ↑", command=self.move_category_up).pack(fill = "x")
        ttk.Button(category_buttons_frame, text="Category Down ↓", command=self.move_category_down).pack(fill = "x", pady=2)
        ttk.Button(category_buttons_frame, text="Delete Category", command=self.delete_category).pack(side = "bottom", fill = "x")
        ttk.Button(category_buttons_frame, text="Reset Categories", command=self.reset_categories).pack(side = "bottom", fill = "x", pady=2)
        
        # Total Value and Item Count Display Row
        row += 1
        metrics_frame = ttk.Frame(main_frame)
        metrics_frame.grid(row=row, column=1, columnspan=2, padx=grid_padx, pady=str(int(grid_pady)+5), sticky="nsew")
        metrics_frame.columnconfigure((0,1,2,3,4), weight=1)
        
        ttk.Label(metrics_frame, text="Total Items:", font=("TkDefaultFont", 12, "bold")).grid(row=0, column=0, padx=5, sticky="e")
        self.total_items_label = ttk.Label(metrics_frame, text="0", font=("TkDefaultFont", 12, "bold"))
        self.total_items_label.grid(row=0, column=1, sticky="w")
        
        ttk.Label(metrics_frame, text="Total Value:", font=("TkDefaultFont", 12, "bold")).grid(row=0, column=3, padx=5, sticky="e")
        self.total_value_label = ttk.Label(metrics_frame, text="$0", font=("TkDefaultFont", 12, "bold"))
        self.total_value_label.grid(row=0, column=4, sticky="w")
        
        # Generate Buttons split-frame Row
        row += 1
        generate_button_frame = ttk.Frame(main_frame)
        generate_button_frame.grid(row=row, column=1, columnspan=2, sticky="ew")
        generate_button_frame.columnconfigure((0, 1), weight=1)
        
        ttk.Button(generate_button_frame, text="Generate Listing", command=self.generate_listing).pack(side="left", fill="x", expand = True, padx=grid_padx, ipady = 10)
        ttk.Button(generate_button_frame, text="Copy to Clipboard", command=self.copy_to_clipboard).pack(side="left", fill="x", expand = True, padx=grid_padx, ipady = 10)
        
        
        # Output area Row
        row += 1
        ttk.Label(main_frame, text="Generated Listing:").grid(row=row, column=0, padx=grid_padx, pady=grid_pady, sticky="w")
        self.output_text = scrolledtext.ScrolledText(main_frame, height=20, width=80)
        self.output_text.grid(row=row, column=1, columnspan=2, padx=grid_padx, pady=grid_pady, sticky="nsew")
        
        save_reset_frame = ttk.Frame(main_frame)
        save_reset_frame.grid(row=row, column=3, padx=grid_padx, pady=grid_pady, sticky="nsew")
        ttk.Button(save_reset_frame, text="Save Config", command=self.save_config).pack(side="top", padx=grid_padx, pady=str(int(grid_pady)*5), fill="both", expand=True)
        ttk.Button(save_reset_frame, text="Reset To Defaults", command=self.reset_defaults).pack(side="bottom", padx=grid_padx, pady=str(int(grid_pady)*5), fill="both", expand=True)
        
        # Configure grid weights for resizing
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(row, weight=1)
        
        # Load defaults
        self.load_config()
        
               
    def load_config(self):
        try:          
            with open(script_dir / "GAFSLister_config.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Clear and set values           
            self.csv_filepath.delete(0, 'end')
            self.csv_filepath.insert(0, config.get('csv_filepath', ''))
            
            # self.timestamp_url.delete(0, 'end')
            # self.timestamp_url.insert(0, config.get('timestamp_url', ''))
            
            self.general_desc.delete("1.0", "end")
            self.general_desc.insert("1.0", config.get('general_desc', ''))
            
            self.shipping_info.delete("1.0", "end")
            self.shipping_info.insert("1.0", config.get('shipping_info', ''))
            
            self.disclaimer.delete("1.0", "end")
            self.disclaimer.insert("1.0", config.get('disclaimer', ''))
            
            # Load category order
            self.category_order = config.get('category_order', [])
            if self.category_order:
                self.append_categories(self.category_order)
            
            # Attempt to load CSV
            if not config.get('csv_filepath', '') == "" and Path(config.get('csv_filepath', '')).exists():
                self.load_products(config.get('csv_filepath', '')) 
            else:
                self.create_csv()
                         
        except Exception as e:
            messagebox.showerror("Error", f"Config file not found. Default config created. \n \n {str(e)}")
            root.focus_force()
            self.create_config()
            self.load_config()
            
            
    def create_config(self):
    #Create initial JSON template with default values
        config = {
            'csv_filepath': default_csv_path,
            'timestamp_url': default_timestamp_url,
            'general_desc': default_general_desc,
            'shipping_info': default_shipping_info,
            'disclaimer': default_disclaimer,
            'category_order': default_category_order
        }

        with open(script_dir / "GAFSLister_config.json", mode='w', encoding='utf-8') as jsonfile:
            json.dump(config, jsonfile)
                  
            
    def save_config(self):
    #Save current configuration to file
        config = {
            'csv_filepath': self.csv_filepath.get(),
            'general_desc': self.general_desc.get("1.0", "end-1c"),
            'shipping_info': self.shipping_info.get("1.0", "end-1c"),
            'disclaimer': self.disclaimer.get("1.0", "end-1c"),
            'category_order': self.category_listbox.get(0,"end")
        }
        
        try:
            if os.path.exists(script_dir / "GAFSLister_config.json"):
                res=messagebox.askquestion("Overwrite file?", "A config file already exists. \n \n Do you wish to overwrite?")
                if res == "yes":
                    with open(script_dir / "GAFSLister_config.json", 'w', encoding='utf-8') as f:
                        json.dump(config, f, indent=2)
                    messagebox.showinfo("Success", "Configuration saved")
            else:
                with open(script_dir / "GAFSLister_config.json", 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2)
                messagebox.showinfo("Success", "Configuration saved")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save config: {str(e)}")
        
    def reset_csv_filepath(self):
        self.csv_filepath.delete(0, 'end')
        self.csv_filepath.insert(0, default_csv_path)
        
    #def reset_url(self):
    #    self.timestamp_url.delete(0, 'end')
    #    self.timestamp_url.insert(0, default_timestamp_url)      
    def reset_description(self):
        self.general_desc.delete("1.0", 'end')
        self.general_desc.insert("1.0", default_general_desc)
    def reset_shipping(self):
        self.shipping_info.delete("1.0", 'end')
        self.shipping_info.insert("1.0", default_shipping_info)
    def reset_disclaimer(self):
        self.disclaimer.delete("1.0", 'end')
        self.disclaimer.insert("1.0", default_disclaimer)
    def reset_categories(self):
        self.category_listbox.delete(0, 'end')
        self.category_order = []
        self.append_categories(default_category_order)
        
    def reset_defaults(self):
    #Reset all defaults
        self.reset_csv_filepath()
        self.reset_description()
        self.reset_shipping()
        self.reset_disclaimer()
        self.reset_categories()
        self.total_items_label.config(text="0")
        self.total_value_label.config(text="$0")
        self.output_text.delete("1.0", 'end')       
        

    def create_csv(self):
    #Create blank CSV template
    #TODO Create custom dialog box with proper button texts
        res=messagebox.askquestion("Create CSV Template?", "A CSV file could not be found. \n \n Would you like to: \n \n Create a template (YES) \n or \n Locate an existing file (NO)?")
        if res == "no":
            self.open_csv()
        if res == "yes":   
            directory_path = filedialog.askdirectory(
                title='Select CSV creation directory'
            )
            filepath=os.path.join(directory_path, "GAFSLister.csv")
            if os.path.exists(filepath):
                res=messagebox.askquestion("Overwrite file?", f"A CSV file already exists at {filepath}. \n \n Do you wish to overwrite?")
                if res == "yes":
                    with open(filepath, mode='w', encoding='utf-8', newline='') as csvfile:
                        writer = csv.DictWriter(csvfile, fieldnames=csv_headers)
                        writer.writeheader()
                    self.csv_filepath.delete(0, 'end')
                    self.csv_filepath.insert(0, filepath)
            else:
                with open(filepath, mode='w', encoding='utf-8', newline='') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=csv_headers)
                    writer.writeheader()
                self.csv_filepath.delete(0, 'end')
                self.csv_filepath.insert(0, filepath)
        
    def open_csv(self):
    #Open file dialog to select CSV file
        filepath = filedialog.askopenfilename(
            title='Select CSV file',
            filetypes=[('CSV files', '*.csv'), ('All files', '*.*')]
        )
        if filepath:
            self.csv_filepath.delete(0, 'end')
            self.csv_filepath.insert(0, filepath)
            self.load_products(filepath)
    
    def load_products(self, filepath):
    #Load CSV file, parse it, and populate category list
        try:
            self.all_products = self.parse_products(filepath)
            self.append_categories(self.all_products)
            self.update_totals()
            messagebox.showinfo("Success", f"Loaded {self.total_items_label.cget('text')} items from CSV")
            root.focus_force()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to parse CSV: {str(e)}")
    
    def parse_products(self, filepath):
    #Parse CSV file and organize products by category
    #Returns a dictionary where each key is a category name and the value is a list of dictionaries of the products & their attributes
        output = {}
        
        with open(filepath, newline='', encoding='utf-8', errors='ignore') as csvfile:
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            
            for index, row in enumerate(reader):
                if index == 0:
                    continue
                
                try:
                    category, brand, item, price, original_price, quantity, description = row
                    price = int(price)
                    original_price = int(original_price)
                    quantity = int(quantity)
                    
                    if category not in output:
                        output[category] = []
                    
                    output[category].append({
                        'category': category,
                        'brand': brand,
                        'item': item,
                        'price': price,
                        'original_price': original_price,
                        'quantity': quantity,
                        'description': description
                    })
                except (ValueError, IndexError):
                    continue
        
        # Sort products within each category by price descending
        for category in output:
            output[category].sort(key=lambda x: x['price'], reverse=True)
        
        return output    
    
    def append_categories(self, category_list):
    #Appends new categories to current category list & listbox
        for category in category_list:
            if category not in self.category_order:
                self.category_order.append(category)
            if category in self.category_listbox.get(0, 'end'):
                pass
            else:
                self.category_listbox.insert('end', category)
                
    #TODO Solve issue where listbox doesn't follow selection when moving up/down past the static view
    def move_category_up(self):
    #Move selected category up in the list
        try:
            self.idxs = self.category_listbox.curselection()
            if not self.idxs:
                return
            for pos in self.idxs:
                if pos==0:
                    continue
                category=self.category_listbox.get(pos)
                self.category_listbox.delete(pos)
                self.category_listbox.insert(pos-1, category)
                self.category_order.pop(pos)
                self.category_order.insert(pos-1, category)
                self.category_listbox.selection_set(pos-1)
        except:
            pass
                
    def move_category_down(self):
    #Move selected category down in the list
        try:
            self.idxs = self.category_listbox.curselection()
            if not self.idxs:
                return
            for pos in self.idxs:
                if pos==self.category_listbox.size()-1:
                    continue
                category=self.category_listbox.get(pos)
                self.category_listbox.delete(pos)
                self.category_listbox.insert(pos+1, category)
                self.category_order.pop(pos)
                self.category_order.insert(pos+1, category)
                self.category_listbox.selection_set(pos+1)
        except:
            pass
        
    def delete_category(self):
    #Delete the selected category from the list
        try:
            self.idxs=self.category_listbox.curselection()
            if not self.idxs:
                return
            for pos in self.idxs:
                self.category_listbox.delete(pos)
                self.category_order.pop(pos)
                self.category_listbox.selection_set(pos)
        except:
            pass
    
    def update_totals(self):
    #Calculate and display total value and item count from all products in active categories
        total_value = 0
        total_items = 0
        for category in self.category_order:
            if category in self.all_products:
                for product in self.all_products[category]:
                    total_items += product['quantity']
                    total_value += product['price'] * product['quantity']            
        
        self.total_value_label.config(text=f"${total_value:,}")
        self.total_items_label.config(text=f"{total_items}")
    
    def generate_product_listings(self, products):
    #Generate formatted markdown listing for all products (product lists are passed in one category at a time)
        product_lines = []
        
        for product in products:
            original_price = product['original_price']
            price = product['price']
            quantity = product['quantity']
            brand = product['brand']
            item = product['item']
            description = product['description']
            is_free = not price
            
            orig_price_str = f"${original_price}"
            price_str = f"${price}" if not is_free else "**FREE**"
            if not is_free and quantity > 1:
                if price == original_price:
                    line = f"* {quantity} @ {price_str}/ea - **{brand} {item}** - {description}"
                else:
                    line = f"* {quantity} @ ~~{orig_price_str}~~ {price_str}/ea - **{brand} {item}** - {description}"
            else:
                if price == original_price:
                    line = f"* {price_str} - **{brand} {item}** - {description}"
                else:
                    line = f"* ~~{orig_price_str}~~ {price_str} - **{brand} {item}** - {description}"
            
            product_lines.append(line)
        
        return product_lines
    
    def generate_listing(self):
    #Generate the complete listing
        if not self.all_products:
            messagebox.showerror("Error", "Please select and load a CSV file first")
            return
        
        try:
            # Generate sections in the order specified by category_order
            sections = []
            for category in self.category_order:
                products = self.all_products.get(category, [])
                if products:
                    sections.append(f'## {category}')
                    product_lines = self.generate_product_listings(products)
                    sections.append('\n'.join(product_lines))
                    sections.append('')
            
            sale_items = '\n'.join(sections)
            
            # Get values from GUI
            # timestamp = self.timestamp_url.get()
            general = self.general_desc.get("1.0", "end-1c")
            shipping = self.shipping_info.get("1.0", "end-1c")
            disc = self.disclaimer.get("1.0", "end-1c")
            
            # Build final layout
            layout = f'''{general}

{shipping}

{sale_items}

{disc}
'''
            
            # Display output
            self.output_text.delete("1.0", "end")
            self.output_text.insert("1.0", layout)
            
            # messagebox.showinfo("Success", "Listing generated successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate listing: {str(e)}")
    
    def copy_to_clipboard(self):
    #Copy output text to clipboard
        output = self.output_text.get("1.0", "end-1c")
        if output:
            self.root.clipboard_clear()
            self.root.clipboard_append(output)
            # messagebox.showinfo("Success", "Listing copied to clipboard!")
        else:
            messagebox.showwarning("Warning", "No listing to copy. Generate one first.")


if __name__ == '__main__':
    root = Tk()
    app = ProductListingGenerator(root)
    root.mainloop()
