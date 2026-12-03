# GAFSHUB-Listing-Loader
A tkinter GUI to import listing info via csv and generate full customized listings for GAFSHUB postings.


This requires Python installed on your computer in order to run. If you do not have Python installed, you can install it [here]([url](https://www.python.org/downloads/))

Once installed I recommend downloading the script into it's own folder that will also hold your CSV upload & Config files.

On first run the script will create a default config file in the same directory of the script. It will also ask if you would like it to create a CSV template; click "Yes" to create a CSV template.
When creating the template you can choose any save location but I would recommend the same folder where the script is located.

Once your template is created, you can customize your General Description, Shipping Info, & Disclaimer sections.
The Categories will populate based on your CSV file which will will complete in the next step.

Click "Save Config" to save your current configuration (CSV file location, General Description, Shipping Info, & Disclaimer, Category Order).

Close the GAFSHUB Listing Generator window.

Open the CSV template and add info for your items. Each column needs to be completed for a row.
Prices are per quantity. So if you have 3 of the same item with a price of $45, the listings will generate as "3 @ $45/ea". To offer as a bundle, set qty to 1 and price to your desired bundle price.
On initial entry for an item, set price & original price to the same value. For pricedrops update the Price field and don't edit the Original Price. Listing will generate as "~~$45~~ $30"
To offer an item for free, set the Price to 0.
Items can be listed in any order.
Do not rearrange columns.

Once your CSV is complete, save and close the file.

Reopen GAFSLister and it should automatically import your csv file. If it does not then your config was most likely not saved (try saving config again) or your csv file is not located where the config says it is.

At this point all of your categories should be listed in the Category Order listbox.
Select a category and use the Category Up Category Down buttons to customize the order.
Categories that do not have listings in your CSV file will be skipped on Listing Generation so no need to delete unused categories unless you want to.
Once you are satisfied with your category order, save the config again. This will save your custom category ordering.

To omit a category with listings from this specific generation (say you have large items to sell but didn't have a box so only want to list your small items) you can delete the category from the listbox.

Click Generate Listing to create the listing below. You can edit it directly there if you wish. Click Copy to Clipboard to copy it to the clipboard.

When you sell an item, delete the row from the CSV template.
