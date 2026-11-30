import ast
with open('D:/ft_userdata/ac11_c06_dev_correction/c06_feasible_variants_dev.py', 'r') as f:
    source = f.read()
ast.parse(source)
print("Syntax OK")
