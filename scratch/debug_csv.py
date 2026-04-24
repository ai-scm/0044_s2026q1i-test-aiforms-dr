import csv

lineas = ['id,nombre,email', '1,Diego,d@d.com']
reader = csv.reader(lineas)
print(f"Header: {next(reader)}")

content = "id,nombre,email\n1,Diego,d@d.com"
reader2 = csv.reader(content.split('\n'))
print(f"Header 2: {next(reader2)}")
