def assign_group(filename, group_patterns):
    filename = str(filename)
    for label, pattern in group_patterns.items():
        if pattern in filename:
            return label
    return 'Unknown'
