class mismatch:
    def logic_clashes(self, props):

        contra, seen = [], {}
        for p in props:
            k = (p["subject"], p["predicate"])
            if k in seen:
                prev = seen[k]
                
                if prev["object"] != p["object"] or prev["negated"] != p["negated"]:
                    contra.append(f"'{p['subject']} {p['predicate']} {prev['object']}' contradicts '{p['subject']} {p['predicate']} {p['object']}'")
            else:
                seen[k] = p
        return contra
    

    def conflict_map(self, suspect_name, new_props, testimony_bank):
        contra = []
        for other, other_props in testimony_bank.items():
            if other == suspect_name:
                continue
            for np in new_props:
                for op in other_props:
                    if np["subject"] == op["subject"] and np["predicate"] == op["predicate"]:
                        if np["object"] != op["object"] or np["negated"] != op["negated"]:
                            contra.append((other, f"{suspect_name} says '{np['subject']} {np['predicate']} {np['object']}' but {other} says '{op['subject']} {op['predicate']} {op['object']}'"))
        return contra