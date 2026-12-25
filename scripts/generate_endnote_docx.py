import os
import re
import shutil
import subprocess
import sys
import glob

def _clean_tex_command(text):
    text = re.sub(r'\\rowcolor\{[^}]*\}', '', text)
    text = re.sub(r'\\textbf\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\textit\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\shortstack\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\mbox\{([^}]*)\}', r'\1', text)
    text = re.sub(r'\\[a-zA-Z]+\*?(\{([^}]*)\})?', '', text)
    text = re.sub(r'[^a-zA-Z0-9\s-]', '', text)
    return text.strip()

def _extract_caption_balanced(table_body):
    pos = table_body.find('\\caption{')
    if pos == -1:
        return ""
    start_idx = pos + len('\\caption{')
    depth = 1
    i = start_idx
    while i < len(table_body) and depth > 0:
        char = table_body[i]
        if char == '{':
            depth += 1
        elif char == '}':
            depth -= 1
            if depth == 0:
                break
        i += 1
    if depth == 0:
        return table_body[start_idx:i].strip()
    return ""

def _clean_latex_caption(text):
    # 1. Protect common symbol replacements
    symbol_map = {
        r'\Gamma': 'Γ',
        r'\gamma': 'γ',
        r'\kappa': 'κ',
        r'\lambda': 'λ',
        r'\omega': 'ω',
        r'\phi': 'φ',
        r'\beta': 'β',
        r'\eta': 'η',
        r'\approx': '≈',
        r'\sim': '∼',
        r'\pm': '±',
        r'\times': '×',
        r'\hbar': 'ħ',
        r'\tau': 'τ',
        r'\theta': 'θ',
        r'\delta': 'δ',
        r'\Delta': 'Δ',
        r'\langle': '⟨',
        r'\rangle': '⟩',
        r'\infty': '∞',
        r'\mu': 'μ',
        r'\pi': 'π',
        r'\epsilon': 'ε',
        r'\sigma': 'σ',
        r'\rho': 'ρ',
        r'\alpha': 'α',
        r'\mathcal{L}': 'L',
    }
    
    # Run symbol map replacements
    for key in sorted(symbol_map.keys(), key=len, reverse=True):
        text = text.replace(key, symbol_map[key])
        
    # 2. Remove formatting wrappers but preserve their inner contents
    for _ in range(5):
        text = re.sub(r'\\[a-zA-Z]+\*?\{([^{}]*)\}', r'\1', text)
        
    # 3. Clean up subscripts/superscripts (loop to handle nested cases):
    for _ in range(5):
        text = re.sub(r'_\{([^{}]+)\}', r'_\1', text)
        text = re.sub(r'\^\{([^{}]+)\}', r'^\1', text)
    
    # 4. Remove any remaining simple LaTeX commands
    text = re.sub(r'\\[a-zA-Z]+\*?', '', text)
    
    # 5. Remove math mode delimiters ($)
    text = text.replace('$', '')
    
    # 6. Clean up spacing
    text = text.replace('~', ' ')
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def _parse_latex_tables(tex_dir):
    table_pattern = re.compile(r'\\begin\{table\*?\}(.*?)\\end\{table\*?\}', re.DOTALL)
    
    # Resolve files in correct sequential reading order
    main_files = discover_tex_files(tex_dir, "main.tex")
    tex_files = []
    for f in main_files:
        p = os.path.join(tex_dir, f)
        if os.path.exists(p):
            tex_files.append(p)
    si_p = os.path.join(tex_dir, "supporting_information.tex")
    if os.path.exists(si_p) and si_p not in tex_files:
        tex_files.append(si_p)
    
    extracted = []
    for fpath in tex_files:
        if "temp_endnote" in fpath or ".venv" in fpath:
            continue
        with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        for match in table_pattern.finditer(content):
            table_body = match.group(1)
            
            # Extract caption using balanced braces
            caption_text = _extract_caption_balanced(table_body)
            if caption_text:
                caption_text = _clean_latex_caption(caption_text)
            
            tabular_start = -1
            for tab_type in ['tabularx', 'tabular*', 'tabular', 'tblr']:
                pos = table_body.find('\\begin{%s}' % tab_type)
                if pos != -1:
                    tabular_start = pos
                    break
            
            first_cell = ""
            ncols = 0
            if tabular_start != -1:
                lines = table_body[tabular_start:].split('\n')
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    if any(line.startswith(p) for p in ['\\begin', '\\caption', '\\label', '\\rowcolor', '\\toprule', '\\midrule', '\\bottomrule', '\\hline', '\\renewcommand', '\\setlength', '\\scriptsize']):
                        continue
                    if '&' in line:
                        parts = line.split('&')
                        first_cell_raw = parts[0].strip()
                        first_cell = _clean_tex_command(first_cell_raw)
                        ncols = len(parts)
                        break
            
            if caption_text and first_cell:
                extracted.append({
                    'first_cell': first_cell,
                    'caption': caption_text,
                    'ncols': ncols,
                    'file': os.path.basename(fpath)
                })
    return extracted

def discover_tex_files(manuscript_dir, main_tex_name="main.tex"):
    main_path = os.path.join(manuscript_dir, main_tex_name)
    if not os.path.exists(main_path):
        return [main_tex_name]
    with open(main_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    content = re.sub(r'%.*$', '', content, flags=re.MULTILINE)
    pattern = re.compile(r'\\(?:input|include)\{([^}]+)\}')
    found = [main_tex_name]
    for m in pattern.finditer(content):
        rel_path = m.group(1).strip()
        if not rel_path.endswith('.tex'):
            rel_path += '.tex'
        found.append(rel_path)
    return found

def parse_author(author_str):
    if not author_str:
        return "Unknown"
    first_author = author_str.split(" and ")[0].strip()
    first_author = first_author.replace("{", "").replace("}", "")
    
    if "," in first_author:
        lastname = first_author.split(",")[0].strip()
    else:
        parts = first_author.split()
        if parts:
            lastname = parts[-1]
        else:
            lastname = first_author
    return lastname

def load_rec_nums_from_endnote(eni_path):
    import tempfile
    import sqlite3
    
    rec_num_map = {}
    if not os.path.exists(eni_path):
        return rec_num_map
    try:
        temp_db = os.path.join(tempfile.gettempdir(), "temp_endnote_sdb.eni")
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
        shutil.copy2(eni_path, temp_db)
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        cursor.execute("SELECT label, id FROM refs WHERE label IS NOT NULL;")
        for label, id_val in cursor.fetchall():
            rec_num_map[label.strip()] = id_val
        conn.close()
        try:
            os.remove(temp_db)
        except Exception:
            pass
        print(f"Loaded {len(rec_num_map)} record numbers from EndNote database: {eni_path}")
    except Exception as e:
        print(f"Error reading EndNote DB {eni_path}: {e}")
    return rec_num_map

def parse_bib(bib_path):
    with open(bib_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    eni_path = os.path.join(os.path.dirname(bib_path), "NN Library.Data", "sdb", "sdb.eni")
    endnote_rec_nums = load_rec_nums_from_endnote(eni_path)
    
    entries = {}
    pattern = re.compile(r'@(\w+)\s*\{\s*([^,\s]+)\s*,', re.IGNORECASE)
    pos = 0
    entry_index = 1
    while True:
        match = pattern.search(content, pos)
        if not match:
            break
        entry_type = match.group(1).lower()
        key = match.group(2)
        
        start_idx = match.end()
        brace_count = 1
        end_idx = start_idx
        for i in range(start_idx, len(content)):
            if content[i] == '{':
                brace_count += 1
            elif content[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    end_idx = i
                    break
        
        entry_text = content[start_idx:end_idx]
        pos = end_idx + 1
        
        fields = {}
        field_pattern = re.compile(r'(\w+)\s*=\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|"([^"]*)"|([^,\n]+))', re.IGNORECASE)
        for f_match in field_pattern.finditer(entry_text):
            name = f_match.group(1).lower()
            val = f_match.group(2) or f_match.group(3) or f_match.group(4)
            if val:
                fields[name] = val.strip()
                
        # Format authors full name for IEEE bibliography
        author_full = fields.get('author', '')
        author_full = author_full.replace('{', '').replace('}', '')
        author_list = []
        for auth in author_full.split(" and "):
            auth = auth.strip()
            if "," in auth:
                parts = auth.split(",")
                lastname = parts[0].strip()
                firstname = parts[1].strip()
                initials = "".join([p[0] + "." for p in firstname.split() if p])
                author_list.append(f"{initials} {lastname}")
            else:
                parts = auth.split()
                if len(parts) > 1:
                    lastname = parts[-1]
                    firstnames = parts[:-1]
                    initials = "".join([p[0] + "." for p in firstnames if p])
                    author_list.append(f"{initials} {lastname}")
                else:
                    author_list.append(auth)
        
        if len(author_list) > 3:
            author_formatted = f"{author_list[0]} \\textit{{et~al.}}"
        elif len(author_list) == 2:
            author_formatted = f"{author_list[0]} and {author_list[1]}"
        elif len(author_list) == 3:
            author_formatted = f"{author_list[0]}, {author_list[1]}, and {author_list[2]}"
        elif author_list:
            author_formatted = author_list[0]
        else:
            author_formatted = "Unknown"
            
        entries[key] = {
            'author': parse_author(fields.get('author', '')),
            'author_full': author_formatted,
            'year': fields.get('year', ''),
            'title': fields.get('title', ''),
            'journal': fields.get('journal', ''),
            'booktitle': fields.get('booktitle', ''),
            'volume': fields.get('volume', ''),
            'number': fields.get('number', ''),
            'pages': fields.get('pages', ''),
            'publisher': fields.get('publisher', ''),
            'rec_num': endnote_rec_nums.get(key, entry_index)
        }
        entry_index += 1
        
    return entries

def format_bib_entry(entry):
    authors = entry.get('author_full', '')
    title = entry.get('title', '')
    journal = entry.get('journal', '')
    volume = entry.get('volume', '')
    number = entry.get('number', '')
    pages = entry.get('pages', '')
    year = entry.get('year', '')
    booktitle = entry.get('booktitle', '')
    
    title = title.replace('{', '').replace('}', '')
    
    ref_str = ""
    if authors:
        ref_str += f"{authors}, "
    if title:
        ref_str += f"\"{title},\" "
    if journal:
        ref_str += f"\\textit{{{journal}}}, "
    elif booktitle:
        ref_str += f"in \\textit{{{booktitle}}}, "
    
    if volume:
        ref_str += f"vol. {volume}, "
    if number:
        ref_str += f"no. {number}, "
    if pages:
        ref_str += f"pp. {pages}, "
    if year:
        ref_str += f"{year}."
    
    ref_str = ref_str.strip()
    if ref_str.endswith(','):
        ref_str = ref_str[:-1] + '.'
        
    return ref_str

def build_label_map(manuscript_dir):
    main_files = discover_tex_files(manuscript_dir, "main.tex")
    
    label_map = {}
    fig_idx = 1
    tab_idx = 1
    eq_idx = 1
    
    for file in main_files:
        path = os.path.join(manuscript_dir, file)
        if not os.path.exists(path):
            continue
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        for label in re.findall(r'\\label\{([^}]+)\}', content):
            label = label.strip()
            if label.startswith("fig:"):
                label_map[label] = str(fig_idx)
                fig_idx += 1
            elif label.startswith("tab:"):
                label_map[label] = str(tab_idx)
                tab_idx += 1
            elif label.startswith("eq:"):
                label_map[label] = str(eq_idx)
                eq_idx += 1
            elif label.startswith("sec:"):
                sec_map = {
                    'sec:intro': '1',
                    'sec:physics': '2',
                    'sec:methods': '3',
                    'sec:methods_opt': '3.4',
                    'sec:results': '4',
                    'sec:discussion': '5',
                    'sec:conclusion': '6',
                    'sec:data': 'Data Availability',
                    'sec:code': 'Code Availability',
                    'sec:ai': 'AI Disclosure'
                }
                label_map[label] = sec_map.get(label, 'Section')

    supp_path = os.path.join(manuscript_dir, "supporting_information.tex")
    if os.path.exists(supp_path):
        with open(supp_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        supp_fig_idx = 1
        supp_tab_idx = 1
        supp_eq_idx = 1
        
        for label in re.findall(r'\\label\{([^}]+)\}', content):
            label = label.strip()
            if label.startswith("fig:"):
                label_map[label] = f"S{supp_fig_idx}"
                supp_fig_idx += 1
            elif label.startswith("tab:"):
                label_map[label] = f"S{supp_tab_idx}"
                supp_tab_idx += 1
            elif label.startswith("eq:"):
                label_map[label] = f"S{supp_eq_idx}"
                supp_eq_idx += 1
                
    return label_map

def build_citation_sequence(manuscript_dir, main_files):
    cited_keys = []
    for file in main_files:
        path = os.path.join(manuscript_dir, file)
        if not os.path.exists(path):
            continue
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        for match in re.finditer(r'\\cite\{([^}]+)\}', content):
            keys = [k.strip() for k in re.split(r',\s*', match.group(1))]
            for key in keys:
                if key not in cited_keys:
                    cited_keys.append(key)
    
    key_to_num = {key: i+1 for i, key in enumerate(cited_keys)}
    return key_to_num, cited_keys

def generate_references_list(cited_keys, bib_dict):
    res = ["\\begin{enumerate}"]
    for key in cited_keys:
        if key in bib_dict:
            detail = format_bib_entry(bib_dict[key])
            res.append(f"\\item {detail}")
        else:
            res.append(f"\\item {key}")
    res.append("\\end{enumerate}")
    return "\n".join(res)

def replace_citations_and_refs(text, key_to_num, label_map, references_text, bib_dict):
    # 1. Replace \cite{key1, key2, ...} with EndNote temporary format: {Author, Year}
    pattern = re.compile(r'\\cite\{([^}]+)\}')
    
    def repl(match):
        keys_str = match.group(1)
        keys = [k.strip() for k in re.split(r',\s*', keys_str)]
        citations = []
        for key in keys:
            if key in bib_dict:
                entry = bib_dict[key]
                author = entry.get('author', 'Unknown')
                year = entry.get('year', '')
                rec_num = entry.get('rec_num', '')
                
                parts = []
                if author:
                    parts.append(author)
                if year:
                    parts.append(year)
                citation_str = ", ".join(parts)
                if rec_num:
                    citation_str += f" \\#{rec_num}"
                citations.append(citation_str)
            else:
                m = re.match(r'^([a-zA-Z\-]+)([0-9]{4})[a-zA-Z]*$', key)
                if m:
                    citations.append(f"{m.group(1)}, {m.group(2)}")
                else:
                    citations.append(key)
        return "\\{" + "; ".join(citations) + "\\}"
        
    text = pattern.sub(repl, text)
    
    # 2. Replace \eqref{eq:label} with (number)
    def eq_repl(match):
        key = match.group(1).strip()
        if key in label_map:
            return f"({label_map[key]})"
        return f"({key})"
    text = re.sub(r'\\eqref\{([^}]+)\}', eq_repl, text)
    
    # 3. Replace \ref{label} with number
    def ref_repl(match):
        key = match.group(1).strip()
        if key in label_map:
            return label_map[key]
        return key
    text = re.sub(r'\\ref\{([^}]+)\}', ref_repl, text)
    
    # 4. Remove bibliography commands — EndNote auto-generates the reference list in Word
    text = re.sub(r'\\bibliography\{[^}]+\}', '', text)
    text = re.sub(r'\\bibliographystyle\{[^}]+\}', '', text)
    
    # 5. Expand \ce{Formula} to Formula with subscripts formatted
    def ce_repl(match):
        formula = match.group(1).strip()
        return re.sub(r'(\d+)', r'\\textsubscript{\1}', formula)
    text = re.sub(r'\\ce\{([^}]+)\}', ce_repl, text)

    # 6. Full table normalization for Pandoc compatibility
    text = normalize_tables_for_pandoc(text)
    
    # 7. Convert math in captions to plain text (prevents Pandoc caption math deletion)
    # text = convert_math_in_captions(text)
    
    return text

def latex_math_to_plain_text(math_str):
    import re
    # 1. Greek letters
    greek = {
        r'\alpha': 'α', r'\beta': 'β', r'\gamma': 'γ', r'\delta': 'δ', r'\epsilon': 'ε',
        r'\theta': 'θ', r'\kappa': 'κ', r'\lambda': 'λ', r'\mu': 'μ', r'\nu': 'ν',
        r'\pi': 'π', r'\rho': 'ρ', r'\sigma': 'σ', r'\tau': 'τ', r'\phi': 'ϕ',
        r'\chi': 'χ', r'\psi': 'ψ', r'\omega': 'ω',
        r'\eta': 'η', r'\xi': 'ξ', r'\zeta': 'ζ', r'\upsilon': 'υ',
        r'\Delta': 'Δ', r'\Gamma': 'Γ', r'\Theta': 'Θ', r'\Lambda': 'Λ',
        r'\Xi': 'Ξ', r'\Pi': 'Π', r'\Sigma': 'Σ', r'\Phi': 'Φ', r'\Psi': 'Ψ',
        r'\Omega': 'Ω'
    }
    for lat, sym in greek.items():
        math_str = math_str.replace(lat, sym)
        
    # 2. Math styles — unwrap formatting wrappers first
    math_str = re.sub(r'\\mathcal\{([A-Za-z0-9]+)\}', r'\1', math_str)
    math_str = re.sub(r'\\mathrm\{([A-Za-z0-9]+)\}', r'\1', math_str)
    math_str = re.sub(r'\\mathit\{([A-Za-z0-9]+)\}', r'\1', math_str)
    math_str = re.sub(r'\\mathbf\{([A-Za-z0-9]+)\}', r'\1', math_str)
    math_str = re.sub(r'\\text\{([A-Za-z0-9\s\-_]+)\}', r'\1', math_str)
    
    # 3. Strip remaining unknown macros BEFORE converting sub/superscripts
    # so that \textsubscript / \textsuperscript we emit next are not stripped.
    math_str = math_str.replace(r'\,', ' ')
    math_str = math_str.replace(r'\;', ' ')
    math_str = math_str.replace(r'\quad', '  ')
    math_str = math_str.replace(r'\times', '×')
    math_str = math_str.replace(r'\approx', '≈')
    math_str = math_str.replace(r'\circ', '°')
    math_str = math_str.replace(r'\pm', '±')
    math_str = re.sub(r'\\[a-zA-Z]+', '', math_str)  # strip leftover macros
    
    # 4. Convert subscripts/superscripts to \textsubscript / \textsuperscript
    # so Pandoc renders them as real sub/superscripts in Word.
    math_str = re.sub(r'_\{([^}]+)\}', r'\\textsubscript{\1}', math_str)
    math_str = re.sub(r'\^\{([^}]+)\}', r'\\textsuperscript{\1}', math_str)
    math_str = re.sub(r'_([A-Za-z0-9])', r'\\textsubscript{\1}', math_str)
    math_str = re.sub(r'\^([A-Za-z0-9])', r'\\textsuperscript{\1}', math_str)
    
    math_str = math_str.strip()
    return math_str

def convert_math_in_captions(text):
    import re
    idx = 0
    while True:
        idx = text.find(r'\caption{', idx)
        if idx == -1:
            break
            
        start_content = idx + len(r'\caption{')
        brace_count = 1
        curr = start_content
        while curr < len(text) and brace_count > 0:
            if text[curr] == '{' and (curr == 0 or text[curr-1] != '\\'):
                brace_count += 1
            elif text[curr] == '}' and (curr == 0 or text[curr-1] != '\\'):
                brace_count -= 1
            curr += 1
            
        if brace_count == 0:
            end_content = curr - 1
            caption_content = text[start_content:end_content]
            
            def math_repl(m):
                math_inner = m.group(1)
                return latex_math_to_plain_text(math_inner)
                
            new_caption_content = re.sub(r'\$([^$]+)\$', math_repl, caption_content)
            text = text[:start_content] + new_caption_content + text[end_content:]
            idx = start_content + len(new_caption_content)
        else:
            idx += 1
            
    return text

def normalize_equations_for_pandoc(text):
    r"""
    Convert align / aligned / gather / multline / flalign / alignat environments
    so Pandoc never sees raw & alignment markers:
    
    Strategy:
      1. Extract each equation environment
      2. Split on \\ (LaTeX newline) to get individual equation rows
      3. Strip & from each row (keeping just the math content)
      4. Strip \nonumber, \label{} per-row tags
      5. Extract any \label{} to attach as a comment after the block
      6. Emit each non-trivial row as a separate \[ ... \] display equation,
         keeping only the last \label{} for cross-references
    """
    import re
    
    # Environments to normalize (with or without *)
    MULTI_ENVS = r'align\*?|aligned|gather\*?|flalign\*?|alignat\*?\{\d+\}|multline\*?|split'
    
    def strip_row(row):
        """Remove & markers, \nonumber, leading/trailing whitespace from one equation row."""
        # Remove \nonumber
        row = re.sub(r'\\nonumber\b', '', row)
        # Remove & markers (alignment points)
        row = row.replace('&', '')
        # Remove \label{...} — we collect them separately
        row = re.sub(r'\\label\{[^}]+\}', '', row)
        # Collapse multiple spaces
        row = re.sub(r'  +', ' ', row)
        return row.strip()
    
    def process_env(full_match):
        env_name = full_match.group(1)   # e.g. 'align', 'aligned', 'align*'
        body     = full_match.group(2)
        
        # Collect all \label{...} from body for the last equation
        labels = re.findall(r'\\label\{([^}]+)\}', body)
        
        # Split on \\ (LaTeX newline) — but not inside nested braces
        # Simple approach: split on \\ that is NOT inside {} 
        rows = re.split(r'\\\\', body)
        
        result_parts = []
        for i, row in enumerate(rows):
            clean = strip_row(row)
            if not clean:
                continue
            # Attach label only to the last non-empty equation
            is_last = (i == len(rows) - 1) or all(
                not strip_row(r) for r in rows[i+1:]
            )
            label_str = ''
            if is_last and labels:
                # Keep last label so \ref{} cross-references resolve
                label_str = f'\n\\label{{{labels[-1]}}}'
            result_parts.append(f'\\[\n{clean}{label_str}\n\\]')
        
        if not result_parts:
            return full_match.group(0)
        return '\n'.join(result_parts)
    
    # Match \begin{env}...\end{env} — handle nested environments carefully
    # We match the outermost environment name; `aligned` is usually nested inside equation
    pattern = re.compile(
        r'\\begin\{(' + MULTI_ENVS + r')\}(.*?)\\end\{\1\}',
        re.DOTALL
    )
    text = pattern.sub(process_env, text)
    
    # Also strip stray & characters that remain in equation environments \[ ... \]
    def clean_display_eq(m):
        return '\\[\n' + m.group(1).replace('&', '') + '\n\\]'
    text = re.sub(r'\\\[\s*(.*?)\s*\\\]', clean_display_eq, text, flags=re.DOTALL)
    
    # Strip stray & from inline math $...$ only when & appears (rare)
    def clean_inline_eq(m):
        inner = m.group(1)
        if '&' in inner:
            return '$' + inner.replace('&', '') + '$'
        return m.group(0)
    text = re.sub(r'\$([^$\n]+)\$', clean_inline_eq, text)
    
    return text



def normalize_tables_for_pandoc(text):
    """
    Normalize LaTeX tables so Pandoc can convert them to Word tables cleanly:
    - Strip unsupported commands: rowcolor, toprule/midrule/bottomrule, multicolumn
      header-only rows, arrayrulecolor, renewcommand arraystretch, setlength tabcolsep
    - Flatten \\shortstack{A\\\\B} -> "A B"
    - Merge multiple tabularx/tabular blocks inside one table float into a single table
    - Expand *{n}{col} column specs and replace custom column types (Y, p{...}) with l/c/X
    """
    import re
    
    def flatten_shortstack(s):
        # \shortstack{A\\B} -> "A B"
        pos = 0
        while True:
            pos = s.find('\\shortstack{', pos)
            if pos == -1:
                break
            start_idx = pos + len('\\shortstack{')
            depth = 1
            i = start_idx
            while i < len(s) and depth > 0:
                if s[i] == '{':
                    depth += 1
                elif s[i] == '}':
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            if depth == 0:
                inner = s[start_idx:i]
                flattened = ' '.join(inner.split('\\\\'))
                s = s[:pos] + flattened + s[i+1:]
                pos = pos + len(flattened)
            else:
                pos += 1
        return s
    
    def clean_column_spec(spec):
        # Expand *{n}{col}
        spec = re.sub(r'\*\{(\d+)\}\{(\w)\}', lambda m: m.group(2) * int(m.group(1)), spec)
        # Replace Y with X (tabularx auto-width)
        spec = spec.replace('Y', 'X')
        # Replace p{...} with l (left column)
        spec = re.sub(r'p\{[^}]+\}', 'l', spec)
        return spec

    def strip_balanced(cmd, text):
        """Strip \\cmd{...} with proper brace balancing, returning inner content."""
        result = []
        i = 0
        pat = re.compile(r'\\' + re.escape(cmd) + r'\{')
        while i < len(text):
            m = pat.search(text, i)
            if not m:
                result.append(text[i:])
                break
            result.append(text[i:m.start()])
            # Find matching closing brace
            depth = 0
            j = m.end() - 1  # position of opening {
            while j < len(text):
                if text[j] == '{':
                    depth += 1
                elif text[j] == '}':
                    depth -= 1
                    if depth == 0:
                        # Keep inner content
                        result.append(text[m.end():j])
                        i = j + 1
                        break
                j += 1
            else:
                result.append(text[m.end():])
                break
        return ''.join(result)

    def strip_table_row_commands(row):
        """Remove Pandoc-incompatible per-row/cell LaTeX commands from a table row."""
        # Remove \rowcolor{...} and \cellcolor{...} (no inner content needed)
        row = re.sub(r'\\rowcolor\{[^}]+\}', '', row)
        row = re.sub(r'\\cellcolor\{[^}]+\}', '', row)
        # Remove \multicolumn{n}{spec}{content} -> content only (simple, spec has no nested braces)
        row = re.sub(r'\\multicolumn\{\d+\}\{[^}]+\}\{([^}]*)\}', r'\1', row)
        # Remove \multirow{n}{*}{content} -> content only
        row = re.sub(r'\\multirow\{\d+\}\{[^}]*\}\{([^}]*)\}', r'\1', row)
        # Flatten \shortstack
        row = flatten_shortstack(row)
        # Remove \textbf{} wrappers — brace-balanced so nested content is preserved
        row = strip_balanced('textbf', row)
        # Remove \mbox{} wrappers — brace-balanced to avoid corruption with nested braces
        row = strip_balanced('mbox', row)
        return row

    def process_table_float(float_text):
        """Process a single table or table* float block."""
        # Strip float-level formatting commands
        float_text = re.sub(r'\\renewcommand\{\\arraystretch\}\{[^}]+\}', '', float_text)
        float_text = re.sub(r'\\setlength\{\\tabcolsep\}\{[^}]+\}', '', float_text)
        float_text = re.sub(r'\\arrayrulecolor\{[^}]+\}', '', float_text)
        float_text = re.sub(r'\\small\b', '', float_text)
        float_text = re.sub(r'\\scriptsize\b', '', float_text)
        float_text = re.sub(r'\\footnotesize\b', '', float_text)
        
        # Find all tabularx/tabular blocks inside this float
        tabular_pat = re.compile(
            r'\\begin\{(tabularx|tabular)\}(\{[^}]+\})?\{([^\n]+)\}(.*?)\\end\{\1\}',
            re.DOTALL
        )
        matches = list(tabular_pat.finditer(float_text))
        
        if len(matches) <= 1:
            # Single tabular block — just clean column spec and strip commands
            def single_repl(m):
                env = m.group(1)
                width_arg = m.group(2) or ''
                col_spec = clean_column_spec(m.group(3).strip())
                body = m.group(4)
                body = process_tabular_body(body)
                return f'\\begin{{{env}}}{width_arg}{{{col_spec}}}{body}\\end{{{env}}}'
            return tabular_pat.sub(single_repl, float_text)
        
        # Multiple tabular blocks: extract captions/labels from float, then
        # merge all rows into a single tabular, separated by a header divider row
        def extract_balanced_caption(text):
            """Extract \\caption{...} with proper brace balancing."""
            m = re.search(r'\\caption\{', text)
            if not m:
                return ''
            start = m.start()
            brace_start = m.end() - 1  # position of opening {
            depth = 0
            for i in range(brace_start, len(text)):
                if text[i] == '{':
                    depth += 1
                elif text[i] == '}':
                    depth -= 1
                    if depth == 0:
                        return text[start:i+1]
            return ''
        
        caption = extract_balanced_caption(float_text)
        label_match = re.search(r'\\label\{([^}]+)\}', float_text)
        label = label_match.group(0) if label_match else ''
        
        # Use widest col spec (most columns)
        best_spec = 'l'
        best_ncols = 0
        for m in matches:
            cs = clean_column_spec(m.group(3).strip())
            ncols = len([c for c in cs if c in 'lcrXp'])
            if ncols > best_ncols:
                best_ncols = ncols
                best_spec = cs
        
        merged_rows = []
        for seg_idx, m in enumerate(matches):
            body = process_tabular_body(m.group(4))
            rows = [r.strip() for r in body.split('\\\\') if r.strip()]
            # Skip pure \hline/\midrule/\toprule/\bottomrule rows
            rows = [r for r in rows if not re.match(r'^\\(hline|midrule|toprule|bottomrule|cline\{[^}]+\})\s*$', r.strip())]
            # Pad rows to best_ncols so column alignment is preserved in the merged table
            padded_rows = []
            for r in rows:
                shortage = best_ncols - (r.count('&') + 1)
                if shortage > 0:
                    r += ' & ' * shortage
                padded_rows.append(r)
            merged_rows.extend(padded_rows)
            # Add a blank separator row between sub-tables
            if seg_idx < len(matches) - 1:
                merged_rows.append(' & '.join([''] * max(best_ncols, 1)))
        
        new_body = ' \\\\\n'.join(merged_rows) + ' \\\\\n'
        
        # Reconstruct: centering + caption + label + single tabularx
        result = '\\begin{table}[htbp]\n\\centering\n'
        if caption:
            result += caption + '\n'
        if label:
            result += label + '\n'
        result += f'\\begin{{tabularx}}{{\\linewidth}}{{{best_spec}}}\n'
        result += new_body
        result += '\\end{tabularx}\n\\end{table}\n'
        return result

    def process_tabular_body(body):
        """Strip unsupported commands from the body of a tabular environment."""
        # Remove rule commands on their own lines
        body = re.sub(r'\\toprule\b', '', body)
        body = re.sub(r'\\midrule\b', '', body)
        body = re.sub(r'\\bottomrule\b', '', body)
        body = re.sub(r'\\hline\b', '', body)
        body = re.sub(r'\\cline\{[^}]+\}', '', body)
        # Strip footnote markers — Pandoc cannot handle \footnotemark inside tables
        body = re.sub(r'\\footnotemark(?:\[\d+\])?', '', body)
        body = re.sub(r'\\footnotetext(?:\[\d+\])?\{[^}]*\}', '', body)
        # Convert inline $...$ math in cells to plain text so Pandoc renders
        # values instead of zero-width spaces in the merged table.
        body = re.sub(r'\$([^$\n]+)\$', lambda m: latex_math_to_plain_text(m.group(1)), body)
        # Strip per-row commands
        lines = body.split('\n')
        clean_lines = [strip_table_row_commands(l) for l in lines]
        return '\n'.join(clean_lines)
    
    # Process table and table* floats
    result_parts = []
    pos = 0
    table_pat = re.compile(r'\\begin\{(table\*?)\}(.*?)\\end\{\1\}', re.DOTALL)
    for m in table_pat.finditer(text):
        result_parts.append(text[pos:m.start()])
        result_parts.append(process_table_float(m.group(0)))
        pos = m.end()
    result_parts.append(text[pos:])
    
    # Also fix any tabularx/tabular outside of table floats
    text = ''.join(result_parts)
    def bare_tabularx_repl(m):
        env = m.group(1)
        width_arg = m.group(2) or ''
        col_spec = clean_column_spec(m.group(3).strip())
        body = process_tabular_body(m.group(4))
        return f'\\begin{{{env}}}{width_arg}{{{col_spec}}}{body}\\end{{{env}}}'
    text = re.compile(
        r'\\begin\{(tabularx|tabular)\}(\{[^}]+\})?\{([^\n]+)\}(.*?)\\end\{\1\}',
        re.DOTALL
    ).sub(bare_tabularx_repl, text)
    
    return text



def main():
    if len(sys.argv) > 1:
        manuscript_dir = sys.argv[1]
    else:
        manuscript_dir = os.path.dirname(os.path.abspath(__file__))
        # Fallback if run from a scratch directory without main.tex
        if not os.path.exists(os.path.join(manuscript_dir, "main.tex")):
            manuscript_dir = "e:/NN/manuscript"
            
    temp_dir = os.path.join(manuscript_dir, "temp_endnote")
    
    # 1. Parse bibliography
    bib_files = glob.glob(os.path.join(manuscript_dir, "*.bib"))
    bib_path = bib_files[0] if bib_files else os.path.join(manuscript_dir, "references.bib")
    bib_dict = parse_bib(bib_path) if os.path.exists(bib_path) else {}
    print(f"Parsed {len(bib_dict)} bibliography entries from: {bib_path}")
    
    # 2. Build cross-reference label mapping
    label_map = build_label_map(manuscript_dir)
    print(f"Built cross-reference map with {len(label_map)} labels.")
    
    # 3. Build citation sequence and number mapping
    main_files = discover_tex_files(manuscript_dir, "main.tex")
    key_to_num, cited_keys = build_citation_sequence(manuscript_dir, main_files)
    references_text = "\\section*{References}\n" + generate_references_list(cited_keys, bib_dict)
    
    # Do the same for SI compiled separately (if present)
    si_exists = os.path.exists(os.path.join(manuscript_dir, "supporting_information.tex"))
    if si_exists:
        si_files = ["supporting_information.tex"]
        si_key_to_num, si_cited_keys = build_citation_sequence(manuscript_dir, si_files)
        si_references_text = "\\section*{References}\n" + generate_references_list(si_cited_keys, bib_dict)
    else:
        si_key_to_num, si_cited_keys, si_references_text = {}, [], ""
    
    # Locate EndNote database dynamically
    data_dirs = glob.glob(os.path.join(manuscript_dir, "*.Data", "sdb", "sdb.eni"))
    eni_path = data_dirs[0] if data_dirs else os.path.join(manuscript_dir, "NN Library.Data", "sdb", "sdb.eni")
    global endnote_rec_nums
    endnote_rec_nums = load_rec_nums_from_endnote(eni_path)
    
    # 4. Recreate directory structure in temp_dir
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)
    os.makedirs(os.path.join(temp_dir, "sections"), exist_ok=True)
    
    styles_src = os.path.join(manuscript_dir, "styles")
    styles_dst = os.path.join(temp_dir, "styles")
    if os.path.exists(styles_src):
        shutil.copytree(styles_src, styles_dst)
        mock_style_path = os.path.join(styles_dst, "general-style.sty")
        with open(mock_style_path, 'w', encoding='utf-8') as f:
            f.write("""\\ProvidesPackage{styles/general-style}
\\RequirePackage{amsmath}
\\RequirePackage{amssymb}
\\newcommand{\\nm}{\\,\\mathrm{nm}}
\\providecommand{\\neff}{n_{\\mathrm{eff}}}
\\newcommand{\\ket}[1]{|#1\\rangle}
\\newcommand{\\bra}[1]{\\langle#1|}
""")
        
    # 5. Process each .tex file
    for root, dirs, files in os.walk(manuscript_dir):
        if "temp_endnote" in root or ".venv" in root:
            continue
        for file in files:
            if file.endswith(".tex"):
                src_path = os.path.join(root, file)
                rel_path = os.path.relpath(src_path, manuscript_dir)
                dest_path = os.path.join(temp_dir, rel_path)
                
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                
                with open(src_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Flatten shortstack headers programmatically for DOCX compilation
                content = re.sub(r'\\shortstack\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', lambda m: m.group(1).replace('\\\\', ' ').replace('\\', '\\\\'), content)
                
                if si_exists and "supporting_information.tex" in src_path:
                    processed_content = replace_citations_and_refs(content, si_key_to_num, label_map, si_references_text, bib_dict)
                else:
                    processed_content = replace_citations_and_refs(content, key_to_num, label_map, references_text, bib_dict)
                    
                # Strip \resizebox{\linewidth}{!}{% ... \end{tabular}} to allow Pandoc to compile these tables
                processed_content = re.sub(r'\\resizebox\{[^{}]*\}\{[^{}]*\}\{%?', '', processed_content)
                processed_content = re.sub(r'\\end\{(tabularx?|tabular\*?|tblr)\}%?\s*\}\s*', r'\\end{\1}', processed_content)
                    
                # Clean up author block (only for the specific authors of this paper)
                if file == "main.tex" and "Islam I. Abdulaal" in content:
                    processed_content = processed_content.replace("\\twocolumn[\\maketitle]", "\\maketitle")
                    author_pattern = re.compile(r'\\author\{([\s\S]+?)\}\s*\\date', re.DOTALL)
                    clean_author_block = (
                        "\\author{\n"
                        "  \\textbf{Islam I. Abdulaal}\\textsuperscript{1} and \\textbf{Omar A. M. Abdelraouf}\\textsuperscript{2,*} \\\\\n"
                        "  \\small \\textsuperscript{1}Department of Electronics and Communication Engineering, Alexandria University, Alexandria 21544, Egypt \\\\\n"
                        "  \\small \\textsuperscript{2}Institute of Materials Research and Engineering (IMRE), Agency for Science, Technology and Research (A*STAR), Singapore 138634 \\\\\n"
                        "  \\small es-eslam.ibrahim2026@alexu.edu.eg \\quad \\textsuperscript{*}Corresponding author: omar\\_abdelrahman@a-star.edu.sg\n"
                        "}"
                    )
                    processed_content = author_pattern.sub(lambda m: clean_author_block + "\n\\date", processed_content)
                    
                with open(dest_path, 'w', encoding='utf-8') as f:
                    f.write(processed_content)
                    
    print("LaTeX files processed into temp directory with references resolved.")
    
    # 6. Invoke Pandoc
    pandoc_exe = os.path.expandvars("%LOCALAPPDATA%/Pandoc/pandoc.exe")
    if not os.path.exists(pandoc_exe):
        pandoc_exe = "pandoc"
        
    bases = ["main"]
    if si_exists:
        bases.append("supporting_information")
        
    for base in bases:
        input_tex = f"{base}.tex"
        output_docx = os.path.join(manuscript_dir, f"{base}.docx")
        
        if os.path.exists(output_docx):
            try:
                with open(output_docx, 'r+b') as f:
                    pass
            except IOError:
                print(f"ERROR: {output_docx} is locked (probably open in Word). Please close it first.")
                shutil.rmtree(temp_dir)
                return
                
        cmd = [
            pandoc_exe,
            input_tex,
            "-o", output_docx,
            "--resource-path=../"
        ]
        
        print(f"Running: {' '.join(cmd)} inside {temp_dir}")
        result = subprocess.run(cmd, cwd=temp_dir, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Successfully generated {output_docx}")
            # Keep a raw backup for troubleshooting
            shutil.copy(output_docx, os.path.splitext(output_docx)[0] + "_pre_style.docx")
            style_docx(output_docx)
        else:
            print(f"Error generating {output_docx}:")
            print(result.stderr)
            
    # 7. Clean up temp_dir and remove old docx versions
    shutil.rmtree(temp_dir)
    print("Cleaned up temp directory.")
    
    for base in bases:
        for suffix in ["_endnote", "_fixed"]:
            old_file = os.path.join(manuscript_dir, f"{base}{suffix}.docx")
            if os.path.exists(old_file):
                try:
                    os.remove(old_file)
                    print(f"Removed older version: {old_file}")
                except Exception as e:
                    print(f"Failed to remove older version {old_file}: {e}")

def set_cell_background(cell, color_hex):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tc_pr = cell._tc.get_or_add_tcPr()
    shd_elems = tc_pr.xpath('w:shd')
    for shd in shd_elems:
        tc_pr.remove(shd)
    
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tc_pr.append(shd)

def set_table_margins(table, top=80, bottom=80, left=120, right=120):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tbl_pr = table._element.xpath('w:tblPr')
    if tbl_pr:
        mar_elems = tbl_pr[0].xpath('w:tblCellMar')
        for mar in mar_elems:
            tbl_pr[0].remove(mar)
            
        tbl_cell_mar = OxmlElement('w:tblCellMar')
        for margin_name, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
            node = OxmlElement(margin_name)
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tbl_cell_mar.append(node)
        tbl_pr[0].append(tbl_cell_mar)

def set_table_borders(table, color="999999", sz="4", val="single"):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tbl_pr = table._element.xpath('w:tblPr')
    if tbl_pr:
        borders_elem = tbl_pr[0].xpath('w:tblBorders')
        if borders_elem:
            tbl_pr[0].remove(borders_elem[0])
        
        tbl_borders = OxmlElement('w:tblBorders')
        
        # Top border
        top = OxmlElement('w:top')
        top.set(qn('w:val'), val)
        top.set(qn('w:sz'), sz)
        top.set(qn('w:space'), '0')
        top.set(qn('w:color'), color)
        tbl_borders.append(top)
        
        # Bottom border
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), val)
        bottom.set(qn('w:sz'), sz)
        bottom.set(qn('w:space'), '0')
        bottom.set(qn('w:color'), color)
        tbl_borders.append(bottom)
        
        # Inside horizontal border
        inside_h = OxmlElement('w:insideH')
        inside_h.set(qn('w:val'), val)
        inside_h.set(qn('w:sz'), sz)
        inside_h.set(qn('w:space'), '0')
        inside_h.set(qn('w:color'), color)
        tbl_borders.append(inside_h)
        
        # Clear left, right, vertical borders
        for side in ['left', 'right', 'insideV']:
            node = OxmlElement(f'w:{side}')
            node.set(qn('w:val'), 'none')
            tbl_borders.append(node)
            
        tbl_pr[0].append(tbl_borders)

def add_page_number_to_footer(doc):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, RGBColor
    for section in doc.sections:
        footer = section.footer
        if not footer.paragraphs:
            p = footer.add_paragraph()
        else:
            p = footer.paragraphs[0]
            
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.text = ""
        
        run = p.add_run()
        fld_char1 = OxmlElement('w:fldChar')
        fld_char1.set(qn('w:fldCharType'), 'begin')
        instr_text = OxmlElement('w:instrText')
        instr_text.set(qn('xml:space'), 'preserve')
        instr_text.text = "PAGE"
        fld_char2 = OxmlElement('w:fldChar')
        fld_char2.set(qn('w:fldCharType'), 'separate')
        fld_char3 = OxmlElement('w:fldChar')
        fld_char3.set(qn('w:fldCharType'), 'end')
        
        run._r.append(fld_char1)
        run._r.append(instr_text)
        run._r.append(fld_char2)
        run._r.append(fld_char3)
        
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

def split_me_element(e_elem, t_elem):
    import copy
    # Trace path from t_elem to e_elem
    path = []
    curr = t_elem
    while curr is not None and curr != e_elem:
        path.append(curr)
        curr = curr.getparent()
    if curr is None:
        return None
    path.append(e_elem)
    path.reverse()
    
    # Clone the element
    new_e_elem = copy.deepcopy(e_elem)
    
    # Find the corresponding t_elem in the clone
    curr_clone = new_e_elem
    for node in path[1:]:
        parent = node.getparent()
        idx = parent.index(node)
        curr_clone = curr_clone[idx]
        
    t_elem_clone = curr_clone
    
    # Split text at '&'
    text = t_elem.text
    amp_idx = text.index('&')
    left = text[:amp_idx].strip()
    right = text[amp_idx + 1:].strip()
    
    t_elem.text = left
    t_elem_clone.text = right
    
    # Prune original element (remove everything after the path)
    for depth in range(len(path) - 1, 0, -1):
        parent = path[depth - 1]
        child = path[depth]
        idx = parent.index(child)
        for sibling in list(parent)[idx + 1:]:
            parent.remove(sibling)
            
    # Prune cloned element (remove everything before the path)
    clone_path = [t_elem_clone]
    curr = t_elem_clone
    while curr != new_e_elem:
        curr = curr.getparent()
        clone_path.append(curr)
    clone_path.reverse()
    
    for depth in range(len(clone_path) - 1, 0, -1):
        parent = clone_path[depth - 1]
        child = clone_path[depth]
        idx = parent.index(child)
        for sibling in list(parent)[:idx]:
            parent.remove(sibling)
            
    return new_e_elem

def set_paragraph_math_size(p, size_pt):
    M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    val_str = str(int(size_pt * 2))
    m_runs = p._element.xpath('.//*[local-name()="r" and namespace-uri()="%s"]' % M_NS)
    for mr in m_runs:
        rPr = mr.find('{%s}rPr' % W_NS)
        if rPr is None:
            rPr = OxmlElement('w:rPr')
            mr.insert(0, rPr)
        sz = rPr.find('{%s}sz' % W_NS)
        if sz is None:
            sz = OxmlElement('w:sz')
            rPr.append(sz)
        sz.set(qn('w:val'), val_str)
        
        szCs = rPr.find('{%s}szCs' % W_NS)
        if szCs is None:
            szCs = OxmlElement('w:szCs')
            rPr.append(szCs)
        szCs.set(qn('w:val'), val_str)

def replace_caption_prefix(p, prefix_type, num_str, separator):
    p_elem = p._element
    child_elements = list(p_elem)
    
    runs_to_remove = []
    prefix_text = ""
    
    for child in child_elements:
        tag = child.tag.split('}')[-1]
        if tag == 'pPr':
            continue
        if tag == 'r':
            r_text = "".join(node.text for node in child.xpath('.//w:t')).strip()
            if not prefix_text and not r_text:
                runs_to_remove.append(child)
                continue
            prefix_text += r_text
            if prefix_text.startswith("Figure") or prefix_text.startswith("Table"):
                runs_to_remove.append(child)
                if ":" in r_text or "." in r_text or (len(runs_to_remove) >= 3 and ":" in prefix_text):
                    break
            else:
                runs_to_remove = []
                break
        else:
            break
            
    for r in runs_to_remove:
        p_elem.remove(r)
        
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    import copy
    
    r_prefix = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    rPr.append(rFonts)
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '18') # 9pt
    rPr.append(sz)
    bold = OxmlElement('w:b')
    rPr.append(bold)
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '000000')
    rPr.append(color)
    r_prefix.append(rPr)
    
    t_prefix = OxmlElement('w:t')
    t_prefix.set(qn('xml:space'), 'preserve')
    if prefix_type == "Figure":
        t_prefix.text = "Figure S" if num_str.startswith("S") else "Figure "
        seq_name = "Figure_SI" if num_str.startswith("S") else "Figure"
        default_num = num_str[1:] if num_str.startswith("S") else num_str
    else:
        t_prefix.text = "Table S" if num_str.startswith("S") else "Table "
        seq_name = "Table_SI" if num_str.startswith("S") else "Table"
        default_num = num_str[1:] if num_str.startswith("S") else num_str
    r_prefix.append(t_prefix)
    
    r_seq = OxmlElement('w:r')
    rPr_seq = OxmlElement('w:rPr')
    rPr_seq.append(copy.deepcopy(rFonts))
    rPr_seq.append(copy.deepcopy(sz))
    rPr_seq.append(copy.deepcopy(bold))
    rPr_seq.append(copy.deepcopy(color))
    r_seq.append(rPr_seq)
    
    fld_char1 = OxmlElement('w:fldChar')
    fld_char1.set(qn('w:fldCharType'), 'begin')
    instr_text = OxmlElement('w:instrText')
    instr_text.set(qn('xml:space'), 'preserve')
    instr_text.text = f"SEQ {seq_name} \\* ARABIC"
    fld_char2 = OxmlElement('w:fldChar')
    fld_char2.set(qn('w:fldCharType'), 'separate')
    t_elem = OxmlElement('w:t')
    t_elem.text = default_num
    fld_char3 = OxmlElement('w:fldChar')
    fld_char3.set(qn('w:fldCharType'), 'end')
    
    r_seq.append(fld_char1)
    r_seq.append(instr_text)
    r_seq.append(fld_char2)
    r_seq.append(t_elem)
    r_seq.append(fld_char3)
    
    r_sep = OxmlElement('w:r')
    rPr_sep = OxmlElement('w:rPr')
    rPr_sep.append(copy.deepcopy(rFonts))
    rPr_sep.append(copy.deepcopy(sz))
    rPr_sep.append(copy.deepcopy(bold))
    rPr_sep.append(copy.deepcopy(color))
    r_sep.append(rPr_sep)
    
    t_sep = OxmlElement('w:t')
    t_sep.set(qn('xml:space'), 'preserve')
    t_sep.text = separator
    r_sep.append(t_sep)
    
    pPr = p_elem.find(qn('w:pPr'))
    insert_idx = 1 if pPr is not None else 0
    
    p_elem.insert(insert_idx, r_prefix)
    p_elem.insert(insert_idx + 1, r_seq)
    p_elem.insert(insert_idx + 2, r_sep)

def style_caption_paragraph(p, prefix_type, num_str, separator):
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import qn
    import re
    import copy
    
    p_text = p.text
    has_latex = ('$' in p_text) or ('\\ce{' in p_text)
    
    if has_latex:
        try:
            p.style = 'Caption'
        except Exception:
            pass
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_together = True
        
        r_prefix = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:ascii'), 'Times New Roman')
        rFonts.set(qn('w:hAnsi'), 'Times New Roman')
        rPr.append(rFonts)
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), '18') # 9pt
        rPr.append(sz)
        bold = OxmlElement('w:b')
        rPr.append(bold)
        color = OxmlElement('w:color')
        color.set(qn('w:val'), '000000')
        rPr.append(color)
        r_prefix.append(rPr)
        
        t_prefix = OxmlElement('w:t')
        t_prefix.set(qn('xml:space'), 'preserve')
        if prefix_type == "Figure":
            t_prefix.text = "Figure S" if num_str.startswith("S") else "Figure "
            seq_name = "Figure_SI" if num_str.startswith("S") else "Figure"
            default_num = num_str[1:] if num_str.startswith("S") else num_str
        else:
            t_prefix.text = "Table S" if num_str.startswith("S") else "Table "
            seq_name = "Table_SI" if num_str.startswith("S") else "Table"
            default_num = num_str[1:] if num_str.startswith("S") else num_str
        r_prefix.append(t_prefix)
        
        r_seq = OxmlElement('w:r')
        rPr_seq = OxmlElement('w:rPr')
        rPr_seq.append(copy.deepcopy(rFonts))
        rPr_seq.append(copy.deepcopy(sz))
        rPr_seq.append(copy.deepcopy(bold))
        rPr_seq.append(copy.deepcopy(color))
        r_seq.append(rPr_seq)
        
        fld_char1 = OxmlElement('w:fldChar')
        fld_char1.set(qn('w:fldCharType'), 'begin')
        instr_text = OxmlElement('w:instrText')
        instr_text.set(qn('xml:space'), 'preserve')
        instr_text.text = f"SEQ {seq_name} \\* ARABIC"
        fld_char2 = OxmlElement('w:fldChar')
        fld_char2.set(qn('w:fldCharType'), 'separate')
        t_elem = OxmlElement('w:t')
        t_elem.text = default_num
        fld_char3 = OxmlElement('w:fldChar')
        fld_char3.set(qn('w:fldCharType'), 'end')
        
        r_seq.append(fld_char1)
        r_seq.append(instr_text)
        r_seq.append(fld_char2)
        r_seq.append(t_elem)
        r_seq.append(fld_char3)
        
        r_sep = OxmlElement('w:r')
        rPr_sep = OxmlElement('w:rPr')
        rPr_sep.append(copy.deepcopy(rFonts))
        rPr_sep.append(copy.deepcopy(sz))
        rPr_sep.append(copy.deepcopy(bold))
        rPr_sep.append(copy.deepcopy(color))
        r_sep.append(rPr_sep)
        
        t_sep = OxmlElement('w:t')
        t_sep.set(qn('xml:space'), 'preserve')
        t_sep.text = separator
        r_sep.append(t_sep)
        
        p.text = ""
        
        p._element.append(r_prefix)
        p._element.append(r_seq)
        p._element.append(r_sep)
        
        body_text = p_text
        if prefix_type == "Figure":
            m_pre = re.match(r'^(Figure\s+)([0-9]+|S[0-9]+)([\s.:\-]*)(.*)$', p_text, re.IGNORECASE)
        else:
            m_pre = re.match(r'^(Table\s+)([0-9]+|S[0-9]+)([\s.:\-]*)(.*)$', p_text, re.IGNORECASE)
            
        if m_pre:
            body_text = m_pre.group(4).strip()
            
        body_text = re.sub(r'\\ce\{NbOCl_?2\}', r'$\\mathrm{NbOCl}_2$', body_text)
        body_text = re.sub(r'\\ce\{SiO_?2\}', r'$\\mathrm{SiO}_2$', body_text)
        
        parts = body_text.split('$')
        
        def latex_to_omath_xml(math_str):
            math_str = math_str.replace(r'\mathrm', '').replace(r'\mathbf', '').replace(r'\mathit', '')
            math_str = math_str.replace(r'\text', '')
            math_str = math_str.replace(r'\,', ' ')
            math_str = re.sub(r'_\{([^}]+)\}', r'_\1', math_str)
            math_str = re.sub(r'\^\{([^}]+)\}', r'^\1', math_str)
            
            syms = {
                r'\approx': '≈', r'\lambda': 'λ', r'\beta': 'β', r'\Delta': 'Δ', r'\omega': 'ω',
                r'\tau': 'τ', r'\Gamma': 'Γ', r'\rightarrow': '→', r'\pm': '±', r'\times': '×',
                r'\cdot': '·', r'\pi': 'π', r'\infty': '∞', r'\theta': 'θ', r'\mu': 'μ',
                r'\sigma': 'σ', r'\partial': '∂', r'\nabla': '∇', r'\mathcal{L}': 'L'
            }
            for lat, unicode_sym in syms.items():
                math_str = math_str.replace(lat, unicode_sym)
                
            math_str = math_str.replace('{', '').replace('}', '')
            pattern = re.compile(
                r'([A-Za-z0-9λβΔωτΓπθμσ\(\)\|]+)(?:_([A-Za-z0-9\-+]+))?(?:\^([A-Za-z0-9\-+\*]+))?'
            )
            
            xml_parts = []
            last_idx = 0
            for m in pattern.finditer(math_str):
                start, end = m.span()
                if start > last_idx:
                    pre_text = math_str[last_idx:start].strip()
                    if pre_text:
                        xml_parts.append(f'<m:r><m:t>{pre_text}</m:t></m:r>')
                base, sub, sup = m.groups()
                if not sub and not sup:
                    xml_parts.append(f'<m:r><m:t>{base}</m:t></m:r>')
                elif sub and not sup:
                    xml_parts.append(f'<m:sSub><m:e><m:r><m:t>{base}</m:t></m:r></m:e><m:sub><m:r><m:t>{sub}</m:t></m:r></m:sub></m:sSub>')
                elif not sub and sup:
                    xml_parts.append(f'<m:sSup><m:e><m:r><m:t>{base}</m:t></m:r></m:e><m:sup><m:r><m:t>{sup}</m:t></m:r></m:sup></m:sSup>')
                else:
                    xml_parts.append(f'<m:sSubSup><m:e><m:r><m:t>{base}</m:t></m:r></m:e><m:sub><m:r><m:t>{sub}</m:t></m:r></m:sub><m:sup><m:r><m:t>{sup}</m:t></m:r></m:sup></m:sSubSup>')
                last_idx = end
            if last_idx < len(math_str):
                post_text = math_str[last_idx:].strip()
                if post_text:
                    xml_parts.append(f'<m:r><m:t>{post_text}</m:t></m:r>')
            return f'<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">{"".join(xml_parts)}</m:oMath>'
            
        for idx_part, part in enumerate(parts):
            if not part:
                continue
            if idx_part % 2 == 1:
                try:
                    p._element.append(parse_xml(latex_to_omath_xml(part)))
                except Exception:
                    run = p.add_run(part)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(0, 0, 0)
            else:
                sub_pattern = re.compile(r'(_[a-zA-Z0-9\-*]+|\^[0-9\-*]+)')
                sub_parts = sub_pattern.split(part)
                for sp in sub_parts:
                    if not sp:
                        continue
                    run = p.add_run()
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(0, 0, 0)
                    if sp.startswith('_'):
                        run.font.subscript = True
                        run.text = sp[1:]
                    elif sp.startswith('^'):
                        run.font.superscript = True
                        run.text = sp[1:]
                    else:
                        run.text = sp
    else:
        replace_caption_prefix(p, prefix_type, num_str, separator)
        
        try:
            p.style = 'Caption'
        except Exception:
            pass
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_together = True
        
        for i, r in enumerate(p.runs):
            if i < 3:
                continue
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(0, 0, 0)
            
    # Apply correct 9pt font size to all math runs in the caption
    set_paragraph_math_size(p, 9.0)


def style_docx(docx_path):
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
    except ImportError:
        print("python-docx is not installed, skipping premium styling.")
        return
        
    if not os.path.exists(docx_path):
        return
        
    print(f"Applying premium academic styling to: {docx_path}")
    doc = Document(docx_path)
    
    # 1. Global normal style (Times New Roman)
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(10)
    font.color.rgb = RGBColor(0x00, 0x00, 0x00) # Standard black
    
    # Ensure Caption style exists in document
    caption_style = None
    try:
        caption_style = doc.styles['Caption']
        caption_font = caption_style.font
        caption_font.name = 'Times New Roman'
        caption_font.size = Pt(9)
        caption_font.italic = False
        caption_font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        caption_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    except Exception:
        pass
        
    # Configure all list, bibliography, reference, and caption styles in document
    for s in doc.styles:
        if hasattr(s, 'font') and s.font is not None:
            name_lower = s.name.lower()
            if 'caption' in name_lower:
                try:
                    s.font.name = 'Times New Roman'
                    s.font.size = Pt(9)
                    s.font.italic = False
                    s.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
                    s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                except Exception:
                    pass
            elif 'list' in name_lower or 'bibliography' in name_lower or 'bib' in name_lower or 'ref' in name_lower:
                try:
                    s.font.name = 'Times New Roman'
                    s.font.size = Pt(9)
                    s.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
                except Exception:
                    pass
    
    # ── 2a. Pre-inject missing table captions BEFORE paragraph loop ─────────
    # Pandoc sometimes drops captions or misplaces them (esp. for tables that
    # immediately follow another table or a figure).  We detect any table
    # that lacks a Caption-style paragraph immediately before it, and insert a
    # placeholder caption paragraph.  The paragraph-styling loop (section 2)
    # then renumbers ALL captions correctly in document order.
    import re
    from docx.oxml import OxmlElement as _OE_pre
    from docx.oxml.ns import qn as _qn_pre

    # Extract captions from all LaTeX files in the manuscript directory
    _tex_dir = os.path.dirname(docx_path)
    _extracted_tables = []
    try:
        _extracted_tables = _parse_latex_tables(_tex_dir)
        print(f"Dynamically parsed {len(_extracted_tables)} table captions from LaTeX.")
    except Exception as _ex:
        print(f"Warning: Could not parse LaTeX tables: {_ex}")

    def _match_table_caption(first_cell_docx, docx_ncols, extracted_tables, matched_indices):
        is_si_docx = "supporting_information" in os.path.basename(docx_path).lower()
        
        clean_docx = re.sub(r'[^a-z0-9]', '', first_cell_docx.lower())
        if not clean_docx:
            return None
        # Try matching with matching column count first (strict)
        for idx, tab in enumerate(extracted_tables):
            if idx in matched_indices:
                continue
            is_si_tab = (tab['file'] == 'supporting_information.tex')
            if is_si_docx != is_si_tab:
                continue
            if tab['ncols'] == docx_ncols:
                clean_latex = re.sub(r'[^a-z0-9]', '', tab['first_cell'].lower())
                if clean_latex and (clean_latex in clean_docx or clean_docx in clean_latex):
                    matched_indices.add(idx)
                    return tab['caption']
        # Fallback to matching column count with word overlap
        docx_words = set(w for w in re.findall(r'[a-z0-9]+', first_cell_docx.lower()) if len(w) > 2)
        if docx_words:
            for idx, tab in enumerate(extracted_tables):
                if idx in matched_indices:
                    continue
                is_si_tab = (tab['file'] == 'supporting_information.tex')
                if is_si_docx != is_si_tab:
                    continue
                if tab['ncols'] == docx_ncols:
                    latex_words = set(w for w in re.findall(r'[a-z0-9]+', tab['first_cell'].lower()) if len(w) > 2)
                    if docx_words & latex_words:
                        matched_indices.add(idx)
                        return tab['caption']
        # Fallback to column count mismatch but strict text match
        for idx, tab in enumerate(extracted_tables):
            if idx in matched_indices:
                continue
            is_si_tab = (tab['file'] == 'supporting_information.tex')
            if is_si_docx != is_si_tab:
                continue
            clean_latex = re.sub(r'[^a-z0-9]', '', tab['first_cell'].lower())
            if clean_latex and (clean_latex in clean_docx or clean_docx in clean_latex):
                matched_indices.add(idx)
                return tab['caption']
        return None

    def _prev_is_caption(tbl_elem, body):
        """True if the XML element immediately before tbl_elem is a caption-style <w:p>."""
        kids = list(body)
        idx = kids.index(tbl_elem)
        if idx == 0:
            return False
        prev = kids[idx - 1]
        if prev.tag.split('}')[-1] != 'p':
            return False
        pPr = prev.find(_qn_pre('w:pPr'))
        if pPr is not None:
            pStyle = pPr.find(_qn_pre('w:pStyle'))
            if pStyle is not None and 'caption' in pStyle.get(_qn_pre('w:val'), '').lower():
                return True
        all_t = ''.join(t.text or '' for t in prev.findall('.//' + _qn_pre('w:t')))
        return all_t.strip().lower().startswith('table')

    from docx.text.paragraph import Paragraph as _Paragraph_pre
    from docx.shared import Pt as _Pt_pre, RGBColor as _RGBColor_pre

    def _inject_raw_caption(tbl_elem, body, cap_text, doc_obj):
        """Insert a bare Caption-style <w:p> immediately before tbl_elem."""
        new_p = _OE_pre('w:p')
        pPr  = _OE_pre('w:pPr')
        pStyle = _OE_pre('w:pStyle')
        pStyle.set(_qn_pre('w:val'), 'Caption')
        pPr.append(pStyle)
        jc = _OE_pre('w:jc')
        jc.set(_qn_pre('w:val'), 'left')
        pPr.append(jc)
        new_p.append(pPr)
        body.insert(list(body).index(tbl_elem), new_p)
        
        # Wrap in python-docx Paragraph
        p_obj = _Paragraph_pre(new_p, doc_obj)
        
        # Parse subscripts and superscripts
        pattern = re.compile(r'(_[a-zA-Z0-9\-*]+|\^[a-zA-Z0-9\-*]+)')
        parts = pattern.split(cap_text)
        
        for part in parts:
            if not part:
                continue
            run = p_obj.add_run()
            run.font.name = 'Times New Roman'
            run.font.size = _Pt_pre(10)
            run.font.italic = True
            run.font.color.rgb = _RGBColor_pre(0x00, 0x00, 0x00)
            
            if part.startswith('_'):
                run.font.subscript = True
                run.text = part[1:]
            elif part.startswith('^'):
                run.font.superscript = True
                run.text = part[1:]
            else:
                run.text = part

    _body_pre = doc.element.body
    _matched_caption_indices = set()
    for _child in list(_body_pre):       # iterate snapshot
        _tag = _child.tag.split('}')[-1] if '}' in _child.tag else _child.tag
        if _tag != 'tbl':
            continue
        if _prev_is_caption(_child, _body_pre):
            continue
        # Find matching python-docx Table object
        _first_cell = ''
        _ncols = 0
        for _tbl in doc.tables:
            if _tbl._tbl is _child:
                if _tbl.rows:
                    _first_cell = _tbl.rows[0].cells[0].text.strip()
                    _ncols = len(_tbl.rows[0].cells)
                break
        # Determine caption body dynamically
        _cap_body = _match_table_caption(_first_cell, _ncols, _extracted_tables, _matched_caption_indices)
        if _cap_body:
            # Use "Table 0:" as placeholder — the paragraph loop will assign the real number
            _inject_raw_caption(_child, _body_pre, f'Table 0: {_cap_body}', doc)

    # 2. Reconstruct Front Matter (Title, Authors, Affiliations, Date)
    title_p = None
    title_idx = None
    for idx, p in enumerate(doc.paragraphs):
        if p.style.name == 'Title':
            title_p = p
            title_idx = idx
            break
            
    custom_elements = set()
    if title_p is not None:
        title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        title_p.paragraph_format.space_before = Pt(12)
        title_p.paragraph_format.space_after = Pt(12)
        for r in title_p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0, 0, 0)
            
        front_matter_end_idx = None
        for idx in range(title_idx + 1, len(doc.paragraphs)):
            p = doc.paragraphs[idx]
            p_style = p.style.name.lower()
            if p_style in ['abstract title', 'abstract'] or p.style.name.startswith('Heading 1'):
                front_matter_end_idx = idx
                break
                
        if front_matter_end_idx is not None:
            original_date_text = None
            for idx in range(title_idx + 1, front_matter_end_idx):
                p = doc.paragraphs[idx]
                if p.style.name == 'Date':
                    original_date_text = p.text.strip()
                    
            paragraphs_to_remove = [doc.paragraphs[i] for i in range(title_idx + 1, front_matter_end_idx)]
            for p in paragraphs_to_remove:
                p._element.getparent().remove(p._element)
                
            p_target = doc.paragraphs[title_idx + 1]
            
            # Authors Paragraph
            author_p = p_target.insert_paragraph_before()
            author_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            author_p.paragraph_format.space_before = Pt(6)
            author_p.paragraph_format.space_after = Pt(6)
            custom_elements.add(author_p._element)
            
            r1 = author_p.add_run("Islam I. Abdulaal")
            r1.font.name = 'Times New Roman'
            r1.font.size = Pt(9)
            
            r2 = author_p.add_run("1")
            r2.font.name = 'Times New Roman'
            r2.font.size = Pt(9)
            r2.font.superscript = True
            
            r3 = author_p.add_run(" and ")
            r3.font.name = 'Times New Roman'
            r3.font.size = Pt(9)
            
            r4 = author_p.add_run("Omar A. M. Abdelraouf")
            r4.font.name = 'Times New Roman'
            r4.font.size = Pt(9)
            
            r5 = author_p.add_run("2,*")
            r5.font.name = 'Times New Roman'
            r5.font.size = Pt(9)
            r5.font.superscript = True
            
            # Affiliation 1
            affil1_p = p_target.insert_paragraph_before()
            affil1_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            affil1_p.paragraph_format.space_after = Pt(3)
            custom_elements.add(affil1_p._element)
            
            r_aff1_sup = affil1_p.add_run("1")
            r_aff1_sup.font.name = 'Times New Roman'
            r_aff1_sup.font.size = Pt(9)
            r_aff1_sup.font.superscript = True
            
            r_aff1_txt = affil1_p.add_run(" Department of Electronics and Communication Engineering, Alexandria University, Alexandria 21544, Egypt")
            r_aff1_txt.font.name = 'Times New Roman'
            r_aff1_txt.font.size = Pt(9)
            
            # Affiliation 2
            affil2_p = p_target.insert_paragraph_before()
            affil2_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            affil2_p.paragraph_format.space_after = Pt(3)
            custom_elements.add(affil2_p._element)
            
            r_aff2_sup = affil2_p.add_run("2")
            r_aff2_sup.font.name = 'Times New Roman'
            r_aff2_sup.font.size = Pt(9)
            r_aff2_sup.font.superscript = True
            
            r_aff2_txt = affil2_p.add_run(" Institute of Materials Research and Engineering (IMRE), Agency for Science, Technology and Research (A*STAR), Singapore 138634")
            r_aff2_txt.font.name = 'Times New Roman'
            r_aff2_txt.font.size = Pt(9)
            
            # Corresponding Author
            cor_p = p_target.insert_paragraph_before()
            cor_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            cor_p.paragraph_format.space_after = Pt(12)
            custom_elements.add(cor_p._element)
            
            r_cor_sup = cor_p.add_run("*")
            r_cor_sup.font.name = 'Times New Roman'
            r_cor_sup.font.size = Pt(9)
            r_cor_sup.font.superscript = True
            
            r_cor_txt = cor_p.add_run(" Corresponding author: ")
            r_cor_txt.font.name = 'Times New Roman'
            r_cor_txt.font.size = Pt(9)
            
            r_cor_email = cor_p.add_run("omar_abdelrahman@a-star.edu.sg")
            r_cor_email.font.name = 'Times New Roman'
            r_cor_email.font.size = Pt(9)
            
            r_cor_sep = cor_p.add_run("; ")
            r_cor_sep.font.name = 'Times New Roman'
            r_cor_sep.font.size = Pt(9)
            
            r_islam_email = cor_p.add_run("es-eslam.ibrahim2026@alexu.edu.eg")
            r_islam_email.font.name = 'Times New Roman'
            r_islam_email.font.size = Pt(9)
            
            # Date (for SI)
            is_si = "supporting_information" in os.path.basename(docx_path).lower()
            if is_si:
                date_p = p_target.insert_paragraph_before()
                date_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                date_p.paragraph_format.space_after = Pt(12)
                custom_elements.add(date_p._element)
                
                r_date = date_p.add_run(original_date_text or "July 2026")
                r_date.font.name = 'Times New Roman'
                r_date.font.size = Pt(9)

    # 3. Paragraph styling loop
    pattern_fig = re.compile(r'^(Figure\s+)([0-9]+|S[0-9]+)([\s.:\-]*)(.*)$', re.IGNORECASE)
    pattern_tab = re.compile(r'^(Table\s+)([0-9]+|S[0-9]+)([\s.:\-]*)(.*)$', re.IGNORECASE)
    is_si = "supporting_information" in os.path.basename(docx_path).lower()
    fig_counter = 1
    tab_counter = 1
    eq_counter = 1
    in_references = False
    
    idx = 0
    while idx < len(doc.paragraphs):
        p = doc.paragraphs[idx]
        p_text = p.text.strip()
        
        # Skip our custom paragraphs and Title
        if p._element in custom_elements or p.style.name == 'Title':
            idx += 1
            continue
            
        style_name = p.style.name
        style_name_lower = style_name.lower()
        
        # Set References flag
        if 'references' in p_text.lower() and style_name.startswith('Heading'):
            in_references = True
            
        # Center paragraphs that contain an inline image (figure)
        has_image = len(p._element.xpath('.//*[local-name()="blip"]')) > 0
        if has_image:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)
            
        # Check if the paragraph contains math elements (equations)
        has_math = len(p._element.xpath('.//*[local-name()="oMath"]')) > 0
        is_display_math = len(p._element.xpath('.//*[local-name()="oMathPara"]')) > 0
        if is_display_math:
            p_elem = p._element
            omp_elems = p_elem.xpath('.//*[local-name()="oMathPara"]')
            if omp_elems:
                omp = omp_elems[0]
                om_elems = omp.xpath('.//*[local-name()="oMath"]')
                if om_elems:
                    om = om_elems[0]
                    p_elem.remove(omp)
                    
                    # Center tab
                    r_tab1 = OxmlElement('w:r')
                    r_tab1.append(OxmlElement('w:tab'))
                    p_elem.append(r_tab1)
                    
                    # Math
                    p_elem.append(om)
                    
                    # Right tab
                    r_tab2 = OxmlElement('w:r')
                    r_tab2.append(OxmlElement('w:tab'))
                    p_elem.append(r_tab2)
                    
                    # Equation Number
                    r_num = OxmlElement('w:r')
                    rPr = OxmlElement('w:rPr')
                    rFonts = OxmlElement('w:rFonts')
                    rFonts.set(qn('w:ascii'), 'Times New Roman')
                    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
                    rPr.append(rFonts)
                    sz = OxmlElement('w:sz')
                    sz.set(qn('w:val'), '24') # 12pt
                    rPr.append(sz)
                    r_num.append(rPr)
                    
                    t = OxmlElement('w:t')
                    eq_num_str = f"(S{eq_counter})" if is_si else f"({eq_counter})"
                    eq_counter += 1
                    t.text = eq_num_str
                    r_num.append(t)
                    r_num.set(qn('xml:space'), 'preserve')
                    p_elem.append(r_num)
                    
                    # Apply tabs layout
                    p.alignment = None
                    pPr = p_elem.get_or_add_pPr()
                    tabs_elem = pPr.find(qn('w:tabs'))
                    if tabs_elem is not None:
                        pPr.remove(tabs_elem)
                    tabs_elem = OxmlElement('w:tabs')
                    
                    tab_center = OxmlElement('w:tab')
                    tab_center.set(qn('w:val'), 'center')
                    tab_center.set(qn('w:pos'), '4680') # 3.25 in
                    tabs_elem.append(tab_center)
                    
                    tab_right = OxmlElement('w:tab')
                    tab_right.set(qn('w:val'), 'right')
                    tab_right.set(qn('w:pos'), '9360') # 6.5 in
                    tabs_elem.append(tab_right)
                    
                    pPr.append(tabs_elem)

        if has_math:
            br_elems = p._element.xpath('.//w:br')
            for br in br_elems:
                br.getparent().remove(br)
            cr_elems = p._element.xpath('.//w:cr')
            for cr in cr_elems:
                cr.getparent().remove(cr)
            brk_elems = p._element.xpath('.//*[local-name()="brk"]')
            for brk in brk_elems:
                brk.getparent().remove(brk)
            for r in p.runs:
                if r.text and '\n' in r.text:
                    r.text = r.text.replace('\n', ' ')
            mt_elems = p._element.xpath('.//*[local-name()="t"]')
            for mt in mt_elems:
                if mt.text and '\n' in mt.text:
                    mt.text = mt.text.replace('\n', ' ')
            p.paragraph_format.keep_together = True
            
        # Determine if it's a figure or table caption
        is_fig = False
        is_tab = False
        if 'image caption' in style_name_lower:
            is_fig = True
        elif 'table caption' in style_name_lower:
            is_tab = True
        elif style_name_lower == 'caption':
            if p_text.startswith("Table ") or p_text.startswith("Table S") or p_text.startswith("Table 0:") or p_text.startswith("Table0:"):
                is_tab = True
            else:
                is_fig = True
                
        # Apply specific styling rules
        
        # Abstract Title
        if style_name_lower == 'abstract title' or p_text == 'Abstract':
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9)
                r.font.bold = True
                r.font.color.rgb = RGBColor(0, 0, 0)
                
        # Abstract Body
        elif style_name_lower == 'abstract':
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT # or Justified
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.15 if is_si else 2.0
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9)
                r.font.bold = False
                r.font.italic = False
                r.font.color.rgb = RGBColor(0, 0, 0)
                
        # Keywords
        elif style_name_lower == 'keywords' or (style_name_lower == 'first paragraph' and idx > 0 and doc.paragraphs[idx-1].style.name.lower() == 'abstract'):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(12)
            p.paragraph_format.line_spacing = 1.15 if is_si else 2.0
            if not p_text.lower().startswith('keywords'):
                original_text = p_text
                p.text = ""
                r_key = p.add_run("Keywords: ")
                r_key.font.name = 'Times New Roman'
                r_key.font.size = Pt(9)
                r_key.font.bold = True
                r_key.font.color.rgb = RGBColor(0, 0, 0)
                
                r_val = p.add_run(original_text)
                r_val.font.name = 'Times New Roman'
                r_val.font.size = Pt(9)
                r_val.font.bold = False
                r_val.font.color.rgb = RGBColor(0, 0, 0)
            else:
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(9)
                    r.font.bold = False
                    r.font.italic = False
                    r.font.color.rgb = RGBColor(0, 0, 0)
                    
        # Headings
        elif style_name.startswith('Heading 1'):
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(12)
                r.font.bold = True
                r.font.italic = False
                r.font.color.rgb = RGBColor(0, 0, 0)
                
        elif style_name.startswith('Heading 2'):
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(12)
                r.font.bold = True
                r.font.italic = False
                r.font.color.rgb = RGBColor(0, 0, 0)
                
        elif style_name.startswith('Heading 3'):
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(12)
                r.font.bold = True
                r.font.italic = False
                r.font.color.rgb = RGBColor(0, 0, 0)
                
        # Captions
        elif is_fig:
            num_str = f"S{fig_counter}" if is_si else f"{fig_counter}"
            fig_counter += 1
            
            m_fig = pattern_fig.match(p_text)
            if m_fig:
                separator = m_fig.group(3) or ": "
                caption_text = m_fig.group(4).strip()
            else:
                separator = ": "
                caption_text = p_text
                
            if idx + 1 < len(doc.paragraphs):
                next_p = doc.paragraphs[idx + 1]
                next_p_text = next_p.text.strip()
                if next_p.style.name in ['Image Caption'] and not (pattern_fig.match(next_p_text) or next_p_text.startswith("Figure")):
                    for child in list(next_p._element):
                        if child.tag.split('}')[-1] != 'pPr':
                            p._element.append(child)
                    next_p._element.getparent().remove(next_p._element)
                    
            style_caption_paragraph(p, "Figure", num_str, separator)
            
        elif is_tab:
            num_str = f"S{tab_counter}" if is_si else f"{tab_counter}"
            tab_counter += 1
            
            m_tab = pattern_tab.match(p_text)
            if m_tab:
                separator = m_tab.group(3) or ": "
                caption_text = m_tab.group(4).strip()
            else:
                colon_pos = p_text.find(':')
                if colon_pos != -1 and colon_pos < 15:
                    separator = ': '
                    caption_text = p_text[colon_pos + 1:].strip()
                else:
                    separator = ": "
                    caption_text = p_text
            
            try:
                p_idx = list(_body_pre).index(p._element)
                next_tbl = None
                for idx_sibling in range(p_idx + 1, len(_body_pre)):
                    sibling = _body_pre[idx_sibling]
                    if sibling.tag.split('}')[-1] == 'tbl':
                        next_tbl = sibling
                        break
                
                if next_tbl is not None:
                    _first_cell = ''
                    _ncols = 0
                    for _tbl in doc.tables:
                        if _tbl._tbl is next_tbl:
                            if _tbl.rows:
                                _first_cell = _tbl.rows[0].cells[0].text.strip()
                                _ncols = len(_tbl.rows[0].cells)
                            break
                    
                    _latex_cap = _match_table_caption(_first_cell, _ncols, _extracted_tables, _matched_caption_indices)
                    if _latex_cap:
                        caption_text = _latex_cap
                        p.text = caption_text
            except Exception:
                pass
                
            style_caption_paragraph(p, "Table", num_str, separator)
            
        # References
        elif in_references or 'bibliography' in style_name_lower or 'bib' in style_name_lower or 'ref' in style_name_lower or 'list' in style_name_lower:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.left_indent = Inches(0.25)
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9)
                r.font.bold = False
                r.font.italic = False
                r.font.color.rgb = RGBColor(0, 0, 0)
                
        # Body text (Default)
        else:
            p.paragraph_format.line_spacing = 1.15 if is_si else 2.0
            p.paragraph_format.space_after = Pt(6)
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10)
                r.font.color.rgb = RGBColor(0, 0, 0)
                
            is_normal_body = (
                not style_name.startswith('Heading')
                and not is_fig
                and not is_tab
                and not has_image
                and not is_display_math
                and not style_name.startswith('List')
                and not p_text.startswith('[')
                and len(p_text) > 0
            )
            if is_normal_body:
                p.paragraph_format.first_line_indent = Inches(0.5)
                
        # Apply correct font size to all math runs in the paragraph
        math_size_pt = 10.0
        if style_name_lower == 'abstract title' or p_text == 'Abstract':
            math_size_pt = 9.0
        elif style_name_lower == 'abstract':
            math_size_pt = 9.0
        elif style_name_lower == 'keywords' or (style_name_lower == 'first paragraph' and idx > 0 and doc.paragraphs[idx-1].style.name.lower() == 'abstract'):
            math_size_pt = 9.0
        elif style_name.startswith('Heading'):
            math_size_pt = 12.0
        elif is_fig or is_tab:
            math_size_pt = 9.0
        elif in_references or 'bibliography' in style_name_lower or 'bib' in style_name_lower or 'ref' in style_name_lower or 'list' in style_name_lower:
            math_size_pt = 9.0
            
        set_paragraph_math_size(p, math_size_pt)
                
        idx += 1
                        
    # 3. Table styling
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, RGBColor
    from docx.oxml.ns import qn as _qn
    from docx.oxml    import OxmlElement as _OE

    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # Clear table-level default borders to avoid grid lines
        tblPr = table._tbl.tblPr
        tblBorders = tblPr.find(_qn('w:tblBorders'))
        if tblBorders is not None:
            tblPr.remove(tblBorders)
        tblBorders = _OE('w:tblBorders')
        for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            border = _OE(f'w:{edge}')
            border.set(_qn('w:val'), 'none')
            tblBorders.append(border)
        tblPr.append(tblBorders)
        
        # Set table-level full width (9072 twips = 6.3 inches)
        tblW = tblPr.find(_qn('w:tblW'))
        if tblW is None:
            tblW = _OE('w:tblW')
            tblPr.append(tblW)
        tblW.set(_qn('w:w'), '9072')
        tblW.set(_qn('w:type'), 'dxa')
        
        # 3a. Column widths: use max word length per column for tight, no-wrap sizing.
        # Rows that are full-span (col 0 text, rest empty) are excluded from sizing
        # because they'll be merged later and shouldn't skew narrow-column widths.
        num_cols = len(table.rows[0].cells) if table.rows else 0
        if num_cols >= 2:
            # 1. Detect if a column contains math runs or has "Speedup" in its header
            _M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
            is_math_col = [False] * num_cols
            is_speedup_col = [False] * num_cols
            for row in table.rows:
                for i, cell in enumerate(row.cells):
                    if i >= num_cols:
                        break
                    # Check for math runs
                    if cell._tc.find('.//{%s}r' % _M_NS) is not None:
                        is_math_col[i] = True
                    # Check for header text "Speedup"
                    if "speedup" in cell.text.lower():
                        is_speedup_col[i] = True

            # Helper to get the actual text length including math runs
            def _get_cell_visual_text(cell):
                normal_text = cell.text.replace('\u200b', '').strip()
                math_text = "".join(t.text for t in cell._tc.findall('.//{%s}t' % _M_NS) if t.text).strip()
                return (normal_text + " " + math_text).strip()

            max_word_lens = [0] * num_cols
            for row_i, row in enumerate(table.rows):
                # Detect full-span rows (merge rows): col 0 has text, all others empty
                cells_text = [row.cells[i].text.strip() for i in range(min(num_cols, len(row.cells)))]
                is_span_row = (
                    len(cells_text) > 1
                    and bool(cells_text[0])
                    and all(not t for t in cells_text[1:])
                )
                if is_span_row:
                    continue  # skip, this row will be merged
                for i, cell in enumerate(row.cells):
                    if i >= num_cols:
                        break
                    cell_text = _get_cell_visual_text(cell)
                    # Cells whose visual text is empty are pure empty cells.
                    is_empty_cell = not cell_text
                    if is_empty_cell:
                        effective = 8
                    else:
                        # max length of any single word (proxy for minimum no-wrap width)
                        word_max = max((len(w) for w in cell_text.split()), default=0)
                        # also factor total length for long single-word-free cells
                        effective = max(word_max, min(len(cell_text), word_max + 4))
                    if effective > max_word_lens[i]:
                        max_word_lens[i] = effective

            max_word_lens = [max(l, 3) for l in max_word_lens]

            PAGE_TWIPS = 9072
            total = sum(max_word_lens)
            widths = []
            for idx_w, l in enumerate(max_word_lens):
                w = int((l / total) * PAGE_TWIPS)
                min_w = 720
                if is_math_col[idx_w]:
                    min_w = 1200
                if is_speedup_col[idx_w]:
                    min_w = 1400
                widths.append(max(w, min_w))

            # Adjust to exactly 9072 while respecting minimums
            sum_w = sum(widths)
            if sum_w != PAGE_TWIPS:
                diff = sum_w - PAGE_TWIPS
                if diff > 0:
                    for _ in range(abs(diff)):
                        # Find column with largest excess above minimum
                        best_idx = -1
                        max_excess = -1
                        for idx_c in range(num_cols):
                            m_w = 1400 if is_speedup_col[idx_c] else (1200 if is_math_col[idx_c] else 720)
                            excess = widths[idx_c] - m_w
                            if excess > max_excess:
                                max_excess = excess
                                best_idx = idx_c
                        if best_idx != -1 and max_excess > 0:
                            widths[best_idx] -= 1
                        else:
                            widest = widths.index(max(widths))
                            widths[widest] -= 1
                else:
                    widths[widths.index(max(widths))] += abs(diff)

            # Set widths, cantSplit, and tblHeader elements
            # Set tblHeader on first row
            header_tr = table.rows[0]._tr
            trPr = header_tr.find(_qn('w:trPr'))
            if trPr is None:
                trPr = _OE('w:trPr')
                header_tr.insert(0, trPr)
            if trPr.find(_qn('w:tblHeader')) is None:
                trPr.append(_OE('w:tblHeader'))

            for row in table.rows:
                # Set cantSplit
                row_tr = row._tr
                row_trPr = row_tr.find(_qn('w:trPr'))
                if row_trPr is None:
                    row_trPr = _OE('w:trPr')
                    row_tr.insert(0, row_trPr)
                if row_trPr.find(_qn('w:cantSplit')) is None:
                    row_trPr.append(_OE('w:cantSplit'))

                # Find unique cells in this row to avoid double-processing merged cells
                unique_cells = []
                last_tc = None
                start_idx = 0
                for i, cell in enumerate(row.cells):
                    if i >= len(widths):
                        break
                    tc = cell._tc
                    if tc != last_tc:
                        if last_tc is not None:
                            unique_cells.append((last_cell, start_idx, i - 1))
                        last_tc = tc
                        last_cell = cell
                        start_idx = i
                if last_tc is not None:
                    unique_cells.append((last_cell, start_idx, min(len(row.cells) - 1, len(widths) - 1)))

                for cell, s_idx, e_idx in unique_cells:
                    cell_width = sum(widths[s_idx : e_idx + 1])
                    tc = cell._tc
                    tcPr = tc.find(_qn('w:tcPr'))
                    if tcPr is None:
                        tcPr = _OE('w:tcPr')
                        tc.insert(0, tcPr)
                    tcW = tcPr.find(_qn('w:tcW'))
                    if tcW is None:
                        tcW = _OE('w:tcW')
                        tcPr.append(tcW)
                    tcW.set(_qn('w:w'), str(cell_width))
                    tcW.set(_qn('w:type'), 'dxa')

        # Helper to set borders
        def set_cell_border(cell, **kwargs):
            tcPr = cell._tc.find(_qn('w:tcPr'))
            if tcPr is None:
                tcPr = _OE('w:tcPr')
                cell._tc.insert(0, tcPr)
            tcBorders = tcPr.find(_qn('w:tcBorders'))
            if tcBorders is None:
                tcBorders = _OE('w:tcBorders')
                tcPr.append(tcBorders)
            for edge in ('top', 'left', 'bottom', 'right'):
                if edge in kwargs:
                    edge_data = kwargs[edge]
                    border = tcBorders.find(_qn(f'w:{edge}'))
                    if border is not None:
                        tcBorders.remove(border)
                    if edge_data is not None:
                        border = _OE(f'w:{edge}')
                        border.set(_qn('w:val'), edge_data.get('val', 'single'))
                        border.set(_qn('w:sz'), str(edge_data.get('sz', 4)))
                        border.set(_qn('w:space'), '0')
                        border.set(_qn('w:color'), edge_data.get('color', 'auto'))
                        tcBorders.append(border)

        # Determine column alignments first (column-level consistency)
        col_alignments = []
        num_rows = len(table.rows)
        num_cols = len(table.rows[0].cells) if num_rows > 0 else 0
        for c_idx in range(num_cols):
            # Default alignment is center
            col_align = WD_ALIGN_PARAGRAPH.CENTER
            
            # Left-align conditions
            if c_idx == 0:
                col_align = WD_ALIGN_PARAGRAPH.LEFT
            else:
                header_text = table.rows[0].cells[c_idx].text.lower()
                if any(k in header_text for k in ["limitation", "interpretation", "description", "parameter", "configuration", "activation", "framework"]):
                    col_align = WD_ALIGN_PARAGRAPH.LEFT
                else:
                    # Check if any cell in this column has a long text string
                    for r_idx in range(1, num_rows):
                        if c_idx < len(table.rows[r_idx].cells):
                            cell_text = table.rows[r_idx].cells[c_idx].text.strip()
                            if len(cell_text) >= 25:
                                col_align = WD_ALIGN_PARAGRAPH.LEFT
                                break
            col_alignments.append(col_align)

        # Style all cells
        for r_idx, row in enumerate(table.rows):
            # Row 0 is always header; any row where all cells are the same object
            # (i.e. a single merged cell spanning the full width) is a sub-header.
            is_header = (r_idx == 0) or (len(set(id(c) for c in row.cells)) == 1)
            is_even_data = (r_idx > 0 and r_idx % 2 == 0)
            is_last = (r_idx == num_rows - 1)
            
            # Alternating backgrounds
            bg_color = "FFFFFF"
                
            for c_idx, cell in enumerate(row.cells):
                set_cell_background(cell, bg_color)
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                
                # Cell margins (padding)
                tcPr = cell._tc.find(_qn('w:tcPr'))
                if tcPr is None:
                    tcPr = _OE('w:tcPr')
                    cell._tc.insert(0, tcPr)
                old_tcMar = tcPr.find(_qn('w:tcMar'))
                if old_tcMar is not None:
                    tcPr.remove(old_tcMar)
                tcMar = _OE('w:tcMar')
                for edge, size in [('top', '100'), ('bottom', '100'), ('left', '150'), ('right', '150')]:
                    m = _OE(f'w:{edge}')
                    m.set(_qn('w:w'), size)
                    m.set(_qn('w:type'), 'dxa')
                    tcMar.append(m)
                tcPr.append(tcMar)
                
                # Borders (Booktabs Style)
                borders = {'left': None, 'right': None}
                if is_header:
                    borders['top'] = {'sz': 12, 'val': 'single', 'color': '000000'}
                    borders['bottom'] = {'sz': 6, 'val': 'single', 'color': '000000'}
                else:
                    borders['top'] = None
                    if is_last:
                        borders['bottom'] = {'sz': 12, 'val': 'single', 'color': '000000'}
                    else:
                        borders['bottom'] = {'sz': 2, 'val': 'single', 'color': 'E0E0E0'}
                set_cell_border(cell, **borders)
                
                # Fonts and alignments
                for p in cell.paragraphs:
                    p.paragraph_format.space_after = Pt(0)
                    if c_idx < len(col_alignments):
                        p.alignment = col_alignments[c_idx]
                        
                    for r in p.runs:
                        r.font.name = 'Times New Roman'
                        r.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
                        r.font.size = Pt(10)
                        if is_header:
                            r.font.bold = True
                    set_paragraph_math_size(p, 10.0)
                            
    # 4. Footer Page Numbers
    add_page_number_to_footer(doc)

    # ── 4b. Merged-cell repair pass ─────────────────────────────────────────
    # Rows in which col-0 has content but all other cells are empty were
    # originally \multicolumn{N}{spec}{text} in LaTeX.  Pandoc strips the span
    # and leaves N separate cells, only the first populated.  We detect these
    # and apply gridSpan + width so they look merged in Word.
    from docx.oxml import OxmlElement as _OE_mg
    from docx.oxml.ns import qn as _qn_mg

    def _merge_spanning_row(row, col_widths, table_width_twips=9072):
        """Merge runs of empty cells in a row.

        Two patterns detected:
        1. Full-span: col 0 has text, all other cells empty → gridSpan all cols.
        2. Partial interior span: col 0 has text, interior cells (1..n-2) empty,
           last cell also has text → merge only the interior cells.
        Both patterns arise from LaTeX \\multicolumn stripping.
        """
        cells = row.cells
        num = len(cells)
        if num < 2:
            return
        texts = [c.text.strip() for c in cells]

        # --- Pattern 1: full-span ---
        if texts[0] and not any(t for t in texts[1:]):
            _apply_gridspan(cells[0]._tc, num, table_width_twips)
            tr = row._tr
            for tc_elem in tr.findall(_qn_mg('w:tc'))[1:]:
                tr.remove(tc_elem)
            return

        # --- Special case: Total trainable parameters row ---
        if texts[0].strip().startswith("Total trainable parameters") and num == 5:
            # Move number from cell 1 to cell 3, preserving run formatting
            p_src = cells[1].paragraphs[0]
            p_dest = cells[3].paragraphs[0]
            for r in list(p_dest.runs):
                p_dest._p.remove(r._r)
            for r in list(p_src.runs):
                p_dest._p.append(r._r)
            for r in list(p_src.runs):
                p_src._p.remove(r._r)

            # Apply gridSpan: cell 0 gets span 3 (Total label), cell 3 gets span 2 (count)
            _apply_gridspan(cells[0]._tc, 3, sum(col_widths[0:3]))
            _apply_gridspan(cells[3]._tc, 2, sum(col_widths[3:5]))

            # Remove the absorbed tcs at indices 1, 2, and 4
            tr = row._tr
            tc_elems = tr.findall(_qn_mg('w:tc'))
            tr.remove(tc_elems[4])
            tr.remove(tc_elems[2])
            tr.remove(tc_elems[1])
            return

        # --- Pattern 2: leading span + last col ---
        # E.g.: col0=text, col1..coln-2=empty, coln-1=text
        # → Merge col0 to span (n-1) columns; keep last col as is.
        if num >= 3 and texts[0] and texts[-1] and not any(t for t in texts[1:-1]):
            span = num - 1   # col0 spans cols 0..n-2
            w = sum(col_widths[0:num-1]) if col_widths else table_width_twips - (col_widths[-1] if col_widths else 0)
            _apply_gridspan(cells[0]._tc, span, w)
            tr = row._tr
            tc_elems = tr.findall(_qn_mg('w:tc'))
            # Remove the now-absorbed empty tcs at indices 1..n-2
            for tc_elem in tc_elems[1:num-1]:
                tr.remove(tc_elem)
            return

        # --- Pattern 3: trailing empty cols ---
        # Find the last populated cell index; merge all empties after it into it.
        last_nonempty = num - 1
        while last_nonempty > 0 and not texts[last_nonempty]:
            last_nonempty -= 1
        trailing_empty = num - 1 - last_nonempty
        if trailing_empty >= 1 and last_nonempty < num - 1:
            span = trailing_empty + 1   # last_nonempty cell + empty cells
            w = sum(col_widths[last_nonempty:]) if col_widths else 0
            if w == 0:
                w = int(table_width_twips * span / num)
            _apply_gridspan(cells[last_nonempty]._tc, span, w)
            tr = row._tr
            tc_elems = tr.findall(_qn_mg('w:tc'))
            for tc_elem in tc_elems[last_nonempty + 1:]:
                tr.remove(tc_elem)
            return

    def _apply_gridspan(tc_elem, span, width_twips):
        """Set gridSpan and tcW on a <w:tc> element."""
        tcPr = tc_elem.find(_qn_mg('w:tcPr'))
        if tcPr is None:
            tcPr = _OE_mg('w:tcPr')
            tc_elem.insert(0, tcPr)
        gs = tcPr.find(_qn_mg('w:gridSpan'))
        if gs is not None:
            tcPr.remove(gs)
        if span > 1:
            gs = _OE_mg('w:gridSpan')
            gs.set(_qn_mg('w:val'), str(span))
            tcPr.insert(0, gs)
        tcW = tcPr.find(_qn_mg('w:tcW'))
        if tcW is None:
            tcW = _OE_mg('w:tcW')
            tcPr.append(tcW)
        tcW.set(_qn_mg('w:w'), str(width_twips))
        tcW.set(_qn_mg('w:type'), 'dxa')

    for _tbl_mg in doc.tables:
        _tbl_w = 9072
        # Get computed column widths for this table (from row 0 or row 1 if row 0 is merged)
        _col_widths = []
        for _r in _tbl_mg.rows:
            _tcs = _r._tr.findall(_qn_mg('w:tc'))
            if len(_tcs) == len(_r.cells):   # no merged rows yet
                for _tc in _tcs:
                    _tcPr = _tc.find(_qn_mg('w:tcPr'))
                    _w = 0
                    if _tcPr is not None:
                        _tcW = _tcPr.find(_qn_mg('w:tcW'))
                        if _tcW is not None:
                            try: _w = int(_tcW.get(_qn_mg('w:w'), '0'))
                            except: pass
                    _col_widths.append(_w)
                break
        for _row_mg in _tbl_mg.rows:
            _merge_spanning_row(_row_mg, _col_widths, _tbl_w)

    # ── 4c. Math font normalisation globally (inside and outside tables) ─────
    # Math runs (<m:r>) inside table cells use the document math font by default.
    # We override <m:rPr> and <w:rPr> to match the table body font (9pt Times New Roman)
    # inside tables, and the body text font (11pt Times New Roman) outside tables.
    _M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
    _W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    import lxml.etree as _etree

    def _m(tag): return '{%s}%s' % (_M, tag)
    def _w(tag): return '{%s}%s' % (_W, tag)

    def _get_parent_table(el):
        p = el.getparent()
        while p is not None:
            if p.tag == _w('tbl'):
                return p
            p = p.getparent()
        return None

    def _get_parent_paragraph(el):
        p = el.getparent()
        while p is not None:
            if p.tag == _w('p'):
                return p
            p = p.getparent()
        return None

    def _style_math_run(mr, size_half_pts, font_name="Times New Roman"):
        # 1. m:rPr
        _mrPr = mr.find(_m('rPr'))
        if _mrPr is None:
            _mrPr = _etree.Element(_m('rPr'))
            mr.insert(0, _mrPr)
        _mrFonts = _mrPr.find(_m('rFonts'))
        if _mrFonts is None:
            _mrFonts = _etree.Element(_m('rFonts'))
            _mrPr.append(_mrFonts)
        _mrFonts.set(_m('ascii'), font_name)
        _mrFonts.set(_m('hAnsi'), font_name)
        _msz = _mrPr.find(_m('sz'))
        if _msz is None:
            _msz = _etree.Element(_m('sz'))
            _mrPr.append(_msz)
        _msz.set(_m('val'), str(size_half_pts))

        # 2. w:rPr (Word run properties inside m:r)
        _wrPr = mr.find(_w('rPr'))
        if _wrPr is None:
            _wrPr = _etree.Element(_w('rPr'))
            # insert at position 0, before m:t or other elements
            mr.insert(0, _wrPr)
        _wrFonts = _wrPr.find(_w('rFonts'))
        if _wrFonts is None:
            _wrFonts = _etree.Element(_w('rFonts'))
            _wrPr.append(_wrFonts)
        _wrFonts.set(_w('ascii'), font_name)
        _wrFonts.set(_w('hAnsi'), font_name)
        _wsz = _wrPr.find(_w('sz'))
        if _wsz is None:
            _wsz = _etree.Element(_w('sz'))
            _wrPr.append(_wsz)
        _wsz.set(_w('val'), str(size_half_pts))

    # Build a map of paragraph elements to Paragraph objects
    para_map = {}
    for p in doc.paragraphs:
        para_map[p._element] = p
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    para_map[p._element] = p

    # Loop over all math runs in the document
    body_elem_m = doc.element.body
    for _mr in body_elem_m.findall('.//%s' % _m('r')):
        _tbl_parent = _get_parent_table(_mr)
        size_half_pts = 20 # default 10pt
        
        _p_elem = _get_parent_paragraph(_mr)
        if _p_elem is not None and _p_elem in para_map:
            p = para_map[_p_elem]
            style_name = p.style.name
            style_name_lower = style_name.lower()
            p_text = p.text.strip()
            
            if _tbl_parent is not None:
                size_half_pts = 20 # 10pt inside tables
            elif p._element in custom_elements:
                size_half_pts = 18 # 9pt
            elif style_name_lower == 'title':
                size_half_pts = 24 # 12pt
            elif style_name_lower == 'abstract title' or p_text == 'Abstract':
                size_half_pts = 18 # 9pt
            elif style_name_lower == 'abstract':
                size_half_pts = 18 # 9pt
            elif style_name_lower == 'keywords' or (style_name_lower == 'first paragraph' and p_text.lower().startswith('keywords')):
                size_half_pts = 18 # 9pt
            elif style_name.startswith('Heading'):
                size_half_pts = 24 # 12pt
            elif 'image caption' in style_name_lower or 'table caption' in style_name_lower or style_name_lower == 'caption':
                size_half_pts = 18 # 9pt
            elif 'bibliography' in style_name_lower or 'bib' in style_name_lower or 'ref' in style_name_lower or 'list' in style_name_lower:
                size_half_pts = 18 # 9pt
            else:
                size_half_pts = 20 # 10pt
        else:
            if _tbl_parent is not None:
                size_half_pts = 20 # 10pt inside tables
            else:
                size_half_pts = 20 # default 10pt
                
        _style_math_run(_mr, size_half_pts)

    # Convert display math to inline inside table cells
    for _tbl_font in doc.tables:
        for _row_font in _tbl_font.rows:
            for _cell_font in _row_font.cells:
                for _oMP in _cell_font._tc.findall('.//%s' % _m('oMathPara')):
                    _oMPPr = _oMP.find(_m('oMathParaPr'))
                    if _oMPPr is None:
                        _oMPPr = _etree.Element(_m('oMathParaPr'))
                        _oMP.insert(0, _oMPPr)
                    _jc = _oMPPr.find(_m('jc'))
                    if _jc is None:
                        _jc = _etree.Element(_m('jc'))
                        _oMPPr.append(_jc)
                    _jc.set(_m('val'), 'inlineDispGap')

    # ── 5. DOCX-LEVEL CONTENT FIXES (bridge layer) ──────────────────────────
    import re as _re
    W_NS   = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    M_NS   = 'http://schemas.openxmlformats.org/officeDocument/2006/math'

    body_elem = doc.element.body

    # ── 5a. Strip stray & from all equation and text runs ────────────────────
    # Strip literal '&' characters that Pandoc leaked from LaTeX alignments
    for m_t in body_elem.findall(f'.//{{{M_NS}}}t'):
        if m_t.text and '&' in m_t.text:
            m_t.text = m_t.text.replace('&', '')

    for w_t in body_elem.findall(f'.//{{{W_NS}}}t'):
        if w_t.text and '&' in w_t.text:
            w_t.text = w_t.text.replace('&', '')

    # ── 5b. Merge single-equation eqArr blocks to one horizontal line ────────
    # For Equation Arrays with <= 1 equality sign (excluding subscripts),
    # and NOT containing optimization keywords (min/max and s.t.),
    # merge the elements so the entire equation displays on a single line.
    def count_equals_in_eqarr(eq_arr):
        count = 0
        for t in eq_arr.findall(f'.//{{{M_NS}}}t'):
            parent = t.getparent()
            is_sub_or_sup = False
            while parent is not None and parent != eq_arr:
                if parent.tag.endswith('sub') or parent.tag.endswith('sup'):
                    is_sub_or_sup = True
                    break
                parent = parent.getparent()
            if not is_sub_or_sup and t.text:
                count += t.text.count('=')
        return count

    def is_optimization_eqarr(eq_arr):
        full_text = ""
        for t in eq_arr.findall(f'.//{{{M_NS}}}t'):
            if t.text:
                full_text += t.text
        has_min_max = 'min' in full_text.lower() or 'max' in full_text.lower()
        has_st = 's.t.' in full_text.lower() or 'subject' in full_text.lower()
        return has_min_max and has_st

    for eq_arr in body_elem.findall(f'.//{{{M_NS}}}eqArr'):
        if count_equals_in_eqarr(eq_arr) <= 1 and not is_optimization_eqarr(eq_arr):
            e_elems = eq_arr.findall(f'{{{M_NS}}}e')
            if e_elems:
                omath = eq_arr.getparent()
                if omath is not None:
                    all_children = []
                    for e_elem in e_elems:
                        for child in e_elem:
                            all_children.append(child)
                    eq_arr_index = omath.index(eq_arr)
                    for i, child in enumerate(all_children):
                        omath.insert(eq_arr_index + i, child)
                    omath.remove(eq_arr)

    # ── 5c. Center-align all display math paragraphs ─────────────────────────
    # Set the word paragraph alignment and OMML math paragraph justification to center.
    from docx.oxml import OxmlElement as _OE
    from docx.oxml.ns import qn as _qn
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    for para in doc.paragraphs:
        if para._element.find(f'.//{{{M_NS}}}oMath') is not None:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            omathpara = para._element.find(f'.//{{{M_NS}}}oMathPara')
            if omathpara is not None:
                omathparapr = omathpara.find(f'{{{M_NS}}}oMathParaPr')
                if omathparapr is None:
                    omathparapr = _OE('m:oMathParaPr')
                    omathpara.insert(0, omathparapr)
                jc = omathparapr.find(f'{{{M_NS}}}jc')
                if jc is None:
                    jc = _OE('m:jc')
                    omathparapr.append(jc)
                jc.set(_qn('m:val'), 'center')

    # ── 5d. Left-align remaining Equation Arrays internally ──────────────────
    # For Equation Arrays that remain (e.g. permittivity, qCWE), left-align
    # the rows with each other inside the Equation Array.
    for eq_arr in body_elem.findall(f'.//{{{M_NS}}}eqArr'):
        eqArrPr = eq_arr.find(f'{{{M_NS}}}eqArrPr')
        if eqArrPr is None:
            eqArrPr = _OE('m:eqArrPr')
            eq_arr.insert(0, eqArrPr)
        baseJc = eqArrPr.find(f'{{{M_NS}}}baseJc')
        if baseJc is None:
            baseJc = _OE('m:baseJc')
            eqArrPr.append(baseJc)
        baseJc.set(_qn('m:val'), 'left')

    # ── 5e. Add spacing after commas in math text runs ───────────────────────
    # For any commas in math text (not in subscripts/superscripts), add en-spaces.
    # We only apply this to display math (wrapped in oMathPara) to avoid spacing inline equations.
    for m_t in body_elem.findall(f'.//{{{M_NS}}}t'):
        parent = m_t.getparent()
        is_sub_or_sup = False
        is_display_math = False
        while parent is not None and parent != body_elem:
            if parent.tag.endswith('sub') or parent.tag.endswith('sup'):
                is_sub_or_sup = True
            if parent.tag.endswith('oMathPara'):
                is_display_math = True
            parent = parent.getparent()
        if is_display_math and not is_sub_or_sup and m_t.text and ',' in m_t.text:
            m_t.text = _re.sub(r',(?!\d)', ',\u2002\u2002', m_t.text)

    # ── 5f. Align all text, headings, and captions to the left ───────────────
    # Skip Title, Author, Date, and display math paragraphs (which are centered).
    # Figures (containing drawings) are center-aligned.
    # All other paragraphs (body text, headings, captions) are set to left alignment.
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    for para in doc.paragraphs:
        style_name = para.style.name
        if style_name in ['Title', 'Author', 'Date']:
            continue
        # Center figures
        is_figure = (style_name == 'Captioned Figure') or (para._element.find(f'.//{{{W_NS}}}drawing') is not None)
        if is_figure:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            continue
        # Skip display math paragraphs
        if para._element.find(f'.//{{{M_NS}}}oMathPara') is not None:
            continue
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # ── 5g. Fix \si{} / \SI{} literal text ──────────────────────────────────
    SI_UNITS = {
        r'\micro\metre\squared': 'μm²', r'\micro\metre': 'μm',
        r'\nano\metre': 'nm',           r'\milli\metre': 'mm',
        r'\pico\second': 'ps',          r'\femto\second': 'fs',
        r'\tera\hertz': 'THz',          r'\giga\hertz': 'GHz',
        r'\hertz': 'Hz',               r'\per\milli\metre': '/mm',
        r'\pico\metre': 'pm',
    }

    def _resolve_unit(raw):
        for macro, sym in SI_UNITS.items():
            raw = raw.replace(macro, sym)
        return _re.sub(r'\\[a-zA-Z]+', '', raw).strip('{} ')

    _SI_PAT = _re.compile(r'\\SI\{([^}]*)\}\{([^}]*)\}')
    _si_PAT = _re.compile(r'\\si\{([^}]*)\}')

    def _fix_si(text):
        text = _SI_PAT.sub(
            lambda m: m.group(1).strip() + '\u202f' + _resolve_unit(m.group(2)), text)
        text = _si_PAT.sub(lambda m: _resolve_unit(m.group(1)), text)
        return text

    for w_t in body_elem.findall(f'.//{{{W_NS}}}t'):
        if w_t.text and ('\\si{' in w_t.text or '\\SI{' in w_t.text):
            w_t.text = _fix_si(w_t.text)
    for m_t in body_elem.findall(f'.//{{{M_NS}}}t'):
        if m_t.text and ('\\si{' in m_t.text or '\\SI{' in m_t.text):
            m_t.text = _fix_si(m_t.text)

    # ── 5c. Add "References" heading ─────────────────────────────────────────
    last_text = doc.paragraphs[-1].text.strip() if doc.paragraphs else ''
    if 'references' not in last_text.lower():
        ref_para = doc.add_paragraph('References')
        try:
            ref_para.style = doc.styles['Heading 1']
        except KeyError:
            pass
        ref_para.paragraph_format.space_before = Pt(12)
        ref_para.paragraph_format.space_after  = Pt(6)
        for run in ref_para.runs:
            run.font.name  = 'Times New Roman'
            run.font.size  = Pt(12)
            run.font.bold  = True
            run.font.color.rgb = RGBColor(0, 0, 0)
    # ─────────────────────────────────────────────────────────────────────────

    doc.save(docx_path)
    print(f"Premium styled DOCX saved: {docx_path}")



if __name__ == "__main__":
    main()
