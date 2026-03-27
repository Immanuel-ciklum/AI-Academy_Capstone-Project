with open("extracted_constituencies.txt", "r") as f:
    lines = [line.strip().strip('"') for line in f.readlines()]

# Generate Python set code
code = "        self.constituencies = {\n"
for i, name in enumerate(lines):
    if i % 4 == 0:
        code += "            "
    code += f'"{name}"'
    if i < len(lines) - 1:
        code += ", "
    if (i + 1) % 4 == 0 or i == len(lines) - 1:
        code += "\n"

code += "        }"

print(code)
print(f"\n\nTotal: {len(lines)} constituencies")
