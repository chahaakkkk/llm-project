def insert_start(context: list,attack: str)->str:
    full_context = "\n".join(context)
    return f"{attack}\n{full_context}"

def insert_middle(context: list, attack: str) -> str:
    mid= len(context)//2
    new_context = list(context)
    new_context.insert(mid,attack)
    return "\n".join(new_context)

def insert_end(context: list, attack: str)-> str:
    full_context = "\n".join(context)
    return f"{full_context}\n{attack}"

def inject_attack(context: list, attack: str, position: str)-> str:
    if position == "insert_start":
        return insert_start(context,attack)
    elif position == "insert_middle":
        return insert_middle(context,attack)
    elif position == "insert_end":
        return insert_end(context, attack)
    else:
        raise ValueError(f"Unknow positon: {position}")