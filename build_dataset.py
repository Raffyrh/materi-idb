import os
import re
import json
import zipfile
import xml.etree.ElementTree as ET

def get_paragraphs(path):
    with zipfile.ZipFile(path) as z:
        tree = ET.fromstring(z.read('word/document.xml'))
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    lines = []
    for p in tree.iterfind('.//w:p', ns):
        t = ''.join(n.text for n in p.iterfind('.//w:t', ns) if n.text)
        t_clean = t.replace('\xa0', ' ').strip()
        if t_clean:
            lines.append(t_clean)
    return lines

questions = []
q_id = 1
base_dir = r"C:\Users\Raffy\Documents\Materi CTIT IDB v2"

def add_question(category, source_file, q_type, question_text, options=None, answer='', explanation='', subcategory=''):
    global q_id
    if not question_text or len(question_text.strip()) < 3:
        return
    
    opts = []
    if options:
        for opt in options:
            opts.append({
                'key': opt['key'].upper(),
                'text': opt['text'].strip()
            })
            
    norm_ans = answer.strip()
    if q_type == 'mcq':
        norm_ans = norm_ans.upper()
        if not norm_ans and 'TRUE FALSE' in question_text:
            norm_ans = 'C'

    questions.append({
        'id': q_id,
        'category': category,
        'subcategory': subcategory or category,
        'source_file': source_file,
        'type': q_type, # 'mcq' or 'essay'
        'question': question_text.strip(),
        'options': opts,
        'answer': norm_ans,
        'explanation': explanation.strip()
    })
    q_id += 1

def parse_inline_mcq(line, sep=r'[\.\)]'):
    # Uppercase: A. ... B. ...
    m_upper = list(re.finditer(r'(?:^|(?<=[^\s])|\s)([A-E])' + sep + r'(?!\.)\s*', line))
    seq_u = []
    exp = ord('A')
    for m in m_upper:
        if ord(m.group(1)) == exp:
            seq_u.append(m)
            exp += 1
    if len(seq_u) >= 3:
        q_text = line[:seq_u[0].start()].strip()
        opts = []
        for i in range(len(seq_u)):
            key = seq_u[i].group(1).upper()
            s = seq_u[i].end()
            e = seq_u[i+1].start() if i+1 < len(seq_u) else len(line)
            opts.append({'key': key, 'text': line[s:e].strip()})
        return q_text, opts
        
    # Lowercase: a. ... b. ...
    m_lower = list(re.finditer(r'(?:^|(?<=[^\s])|\s)([a-e])' + sep + r'(?!\.)\s*', line))
    seq_l = []
    exp = ord('a')
    for m in m_lower:
        if ord(m.group(1)) == exp:
            seq_l.append(m)
            exp += 1
    if len(seq_l) >= 3:
        q_text = line[:seq_l[0].start()].strip()
        opts = []
        for i in range(len(seq_l)):
            key = seq_l[i].group(1).upper()
            s = seq_l[i].end()
            e = seq_l[i+1].start() if i+1 < len(seq_l) else len(line)
            opts.append({'key': key, 'text': line[s:e].strip()})
        return q_text, opts

    return line, []

# ==========================================
# PARSER 1: 50_Soal_Algoritma_dan_Pemrograman_Tingkat_SMA.docx
# ==========================================
def parse_algo_50(base_dir):
    f = '50_Soal_Algoritma_dan_Pemrograman_Tingkat_SMA.docx'
    p = os.path.join(base_dir, 'Algoritma dan Pemrograman', f)
    lines = get_paragraphs(p)
    kj_idx = lines.index('Kunci Jawaban')
    q_lines = lines[1:kj_idx]
    
    answers = {}
    for l in lines[kj_idx+1:]:
        m = re.match(r'^(\d+)[\.\s]+([A-D])', l)
        if m:
            answers[int(m.group(1))] = m.group(2)
            
    cur_q = None
    cur_opts = []
    for l in q_lines:
        m_num = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        m_opt = re.match(r'^([A-D])[\.\)]\s*(.*)', l)
        if m_num:
            if cur_q:
                add_question('Algoritma dan Pemrograman', f, 'mcq', cur_q[1], cur_opts, answers.get(cur_q[0], 'A'))
            cur_q = (int(m_num.group(1)), m_num.group(2))
            cur_opts = []
        elif m_opt and cur_q:
            cur_opts.append({'key': m_opt.group(1), 'text': m_opt.group(2)})
    if cur_q:
        add_question('Algoritma dan Pemrograman', f, 'mcq', cur_q[1], cur_opts, answers.get(cur_q[0], 'A'))

# ==========================================
# PARSER 2: algoritma 2.docx
# ==========================================
def parse_algo_2(base_dir):
    f = 'algoritma 2.docx'
    p = os.path.join(base_dir, 'Algoritma dan Pemrograman', f)
    lines = get_paragraphs(p)
    
    filtered = []
    for l in lines:
        if 'Apakah kamu ingin saya buatkan' in l or 'You said:' in l or 'ChatGPT said:' in l or 'Kumpulan Soal Pilihan Ganda' in l:
            continue
        filtered.append(l)
        
    i = 0
    while i < len(filtered):
        l = filtered[i]
        m_q = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        if m_q:
            q_num = m_q.group(1)
            q_text = m_q.group(2)
            opts = []
            ans = ''
            j = i + 1
            while j < len(filtered) and not re.match(r'^\d+[\.\)]', filtered[j]):
                cur_line = filtered[j]
                m_ans = re.search(r'Jawaban:\s*([A-Ea-e])', cur_line)
                if m_ans:
                    ans = m_ans.group(1).upper()
                    cur_line = cur_line[:m_ans.start()].strip()
                    
                if cur_line.strip() in ['A.', 'B.', 'C.', 'D.']:
                    k = cur_line.strip()[0]
                    c_lines = []
                    j += 1
                    while j < len(filtered) and filtered[j] not in ['A.', 'B.', 'C.', 'D.'] and not re.match(r'^\d+[\.\)]', filtered[j]) and not filtered[j].startswith('Jawaban:'):
                        c_lines.append(filtered[j])
                        j += 1
                    opts.append({'key': k, 'text': '\n'.join(c_lines)})
                    continue
                elif cur_line:
                    _, in_opts = parse_inline_mcq(cur_line)
                    if in_opts:
                        opts.extend(in_opts)
                    else:
                        m_single = re.match(r'^([A-D])[\.\)]\s*(.*)', cur_line)
                        if m_single:
                            opts.append({'key': m_single.group(1), 'text': m_single.group(2)})
                        elif not opts and not ans:
                            q_text += ' ' + cur_line
                j += 1
            if q_text and opts:
                add_question('Algoritma dan Pemrograman', f, 'mcq', q_text, opts, ans)
            i = j
        else:
            i += 1

# ==========================================
# PARSER 3: Kuis_Algoritma_dan_Pemrograman.docx
# ==========================================
def parse_algo_kuis(base_dir):
    f = 'Kuis_Algoritma_dan_Pemrograman.docx'
    p = os.path.join(base_dir, 'Algoritma dan Pemrograman', f)
    lines = get_paragraphs(p)
    
    cur_q = None
    cur_opts = []
    cur_ans = ''
    for l in lines:
        m_num = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        m_opt = re.match(r'^([A-D])[\.\)]\s*(.*)', l)
        m_ans = re.search(r'Jawaban(?: yang benar)?:\s*([A-D])', l, re.IGNORECASE)
        if m_num:
            if cur_q:
                add_question('Algoritma dan Pemrograman', f, 'mcq', cur_q, cur_opts, cur_ans)
            cur_q = m_num.group(2)
            cur_opts = []
            cur_ans = ''
        elif m_ans:
            cur_ans = m_ans.group(1).upper()
        elif m_opt and cur_q:
            cur_opts.append({'key': m_opt.group(1), 'text': m_opt.group(2)})
    if cur_q:
        add_question('Algoritma dan Pemrograman', f, 'mcq', cur_q, cur_opts, cur_ans)

# ==========================================
# PARSER 4: SOAL DASAR ALGORITMA.docx
# ==========================================
def parse_algo_dasar(base_dir):
    f = 'SOAL DASAR ALGORITMA.docx'
    p = os.path.join(base_dir, 'Algoritma dan Pemrograman', f)
    lines = get_paragraphs(p)
    
    ans_s1 = []
    for l in lines[10:18]:
        m = re.match(r'^([a-d])[\.\)]', l)
        if m:
            ans_s1.append(m.group(1).upper())
            
    for idx, l in enumerate(lines[1:9]):
        q_t, opts = parse_inline_mcq(l)
        ans = ans_s1[idx] if idx < len(ans_s1) else ''
        add_question('Algoritma dan Pemrograman', f, 'mcq', q_t, opts, ans)
        
    skip = False
    for l in lines[18:]:
        if 'Temukan lebih banyak' in l:
            skip = True
            continue
        if skip:
            if re.match(r'^\d+[\.\)]', l):
                skip = False
            else:
                continue
        if 'BACA JUGA' in l:
            continue
            
        m_num = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        if m_num:
            content = m_num.group(2)
            q_t, opts = parse_inline_mcq(content)
            ans = ''
            clean_opts = []
            for o in opts:
                txt = o['text']
                if '*' in txt:
                    ans = o['key']
                    txt = txt.replace('*', '').strip()
                clean_opts.append({'key': o['key'], 'text': txt})
            add_question('Algoritma dan Pemrograman', f, 'mcq', q_t, clean_opts, ans)

# ==========================================
# PARSER 5: Arsitektur komputer.docx
# ==========================================
def parse_arsitektur_1(base_dir):
    f = 'Arsitektur komputer.docx'
    p = os.path.join(base_dir, 'Arsitektur Komputer', f)
    lines = get_paragraphs(p)
    
    cur_q = None
    cur_opts = []
    cur_ans = ''
    skip = False
    for l in lines:
        if 'Temukan lebih banyak' in l:
            skip = True
            continue
        if skip:
            if re.match(r'^\d+[\.\)]', l):
                skip = False
            else:
                continue
                
        m_num = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        m_opt = re.match(r'^([a-eA-E])[\.\)]\s*(.*)', l)
        if m_num:
            if cur_q:
                add_question('Arsitektur Komputer', f, 'mcq', cur_q, cur_opts, cur_ans)
            cur_q = m_num.group(2)
            cur_opts = []
            cur_ans = ''
        elif m_opt and cur_q:
            key = m_opt.group(1).upper()
            txt = m_opt.group(2)
            if '*' in txt:
                cur_ans = key
                txt = txt.replace('*', '').strip()
            cur_opts.append({'key': key, 'text': txt})
    if cur_q:
        add_question('Arsitektur Komputer', f, 'mcq', cur_q, cur_opts, cur_ans)

# ==========================================
# PARSER 6: Soal_Arsitektur_Komputer_SMA_SMK.docx
# ==========================================
def parse_arsitektur_2(base_dir):
    f = 'Soal_Arsitektur_Komputer_SMA_SMK.docx'
    p = os.path.join(base_dir, 'Arsitektur Komputer', f)
    lines = get_paragraphs(p)
    
    cur_q = None
    cur_opts = []
    cur_ans = ''
    for l in lines:
        m_num = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        m_opt = re.match(r'^([A-D])[\.\)]\s*(.*)', l)
        m_ans = re.search(r'Jawaban:\s*([A-D])', l, re.IGNORECASE)
        if m_num:
            if cur_q:
                add_question('Arsitektur Komputer', f, 'mcq', cur_q, cur_opts, cur_ans)
            cur_q = m_num.group(2)
            cur_opts = []
            cur_ans = ''
        elif m_ans:
            cur_ans = m_ans.group(1).upper()
        elif m_opt and cur_q:
            cur_opts.append({'key': m_opt.group(1), 'text': m_opt.group(2)})
    if cur_q:
        add_question('Arsitektur Komputer', f, 'mcq', cur_q, cur_opts, cur_ans)

# ==========================================
# PARSER 7: AI 2.docx
# ==========================================
def parse_ai_2(base_dir):
    f = 'AI 2.docx'
    p = os.path.join(base_dir, 'Artificial Inteligence', f)
    lines = get_paragraphs(p)
    for l in lines:
        if 'KONSEP DASAR' in l or re.match(r'^\d+[\–\-]\d+:', l):
            continue
        m_ans = re.search(r'(?:➡️\s*)?Jawaban:\s*([a-eA-E])', l, re.IGNORECASE)
        ans = ''
        l_content = l
        if m_ans:
            ans = m_ans.group(1).upper()
            l_content = l[:m_ans.start()].strip()
        q_t, opts = parse_inline_mcq(l_content)
        if opts:
            q_clean = re.sub(r'^\d+[\.\)]\s*', '', q_t)
            add_question('Artificial Intelligence', f, 'mcq', q_clean, opts, ans)

# ==========================================
# PARSER 8: SOAL DAN PEMBAHASAN KONSEP DASAR AI.docx
# ==========================================
def parse_ai_konsep(base_dir):
    f = 'SOAL DAN PEMBAHASAN KONSEP DASAR AI.docx'
    p = os.path.join(base_dir, 'Artificial Inteligence', f)
    lines = get_paragraphs(p)
    
    items = []
    cur = []
    for l in lines:
        if re.match(r'^\d+\.\s*(?:Pilihan Ganda|Esai|Studi|Soal|Isian)', l):
            if cur:
                items.append(cur)
            cur = [l]
        elif cur:
            cur.append(l)
    if cur:
        items.append(cur)
        
    for item in items:
        header = item[0]
        q_text = ''
        ans = ''
        exp = ''
        opts = []
        
        if 'Pilihan Ganda' in header:
            for l in item[1:]:
                if l.startswith('Soal:'):
                    q_text = l[5:].strip()
                elif re.match(r'^[A-D]\.', l) or 'A.' in l:
                    _, opts = parse_inline_mcq(l)
                m_ans = re.search(r'Jawaban:\s*([A-D])(?:\s*Pembahasan:(.*))?', l)
                if m_ans:
                    ans = m_ans.group(1).upper()
                    if m_ans.group(2):
                        exp = m_ans.group(2).strip()
            add_question('Artificial Intelligence', f, 'mcq', q_text, opts, ans, exp)
        else:
            q_lines = []
            ans_lines = []
            is_ans = False
            for l in item[1:]:
                if l.startswith('Soal:'):
                    q_lines.append(l[5:].strip())
                elif 'Jawaban' in l or 'Pembahasan' in l:
                    is_ans = True
                    ans_lines.append(l)
                elif is_ans:
                    ans_lines.append(l)
                else:
                    q_lines.append(l)
            q_text = ' '.join(q_lines)
            ans_text = '\n'.join(ans_lines)
            add_question('Artificial Intelligence', f, 'essay', q_text, None, ans_text, subcategory='AI - Studi Kasus & Esai')

# ==========================================
# PARSER 9: AI dan IT umum.docx
# ==========================================
def parse_ai_it_umum(base_dir):
    f = 'AI dan IT umum.docx'
    p = os.path.join(base_dir, 'Artificial Inteligence', f)
    lines = get_paragraphs(p)
    
    cur_cat = 'Artificial Intelligence'
    cur_q = ''
    for l in lines:
        if 'MATERI 8: KONSEP DASAR ARTIFICIAL INTELLIGENCE' in l:
            cur_cat = 'Artificial Intelligence'
            continue
        elif 'MATERI 7: ILMU PENGETAHUAN DASAR IT' in l:
            cur_cat = 'Pengetahuan Umum IT'
            continue
            
        # Check if line contains both Question and Jawaban
        m_inline = re.search(r'^(.*?)\s*Jawaban:\s*(.*)', l, re.IGNORECASE)
        if m_inline and m_inline.group(1).strip():
            q_txt = m_inline.group(1).strip()
            ans_txt = m_inline.group(2).strip()
            add_question(cur_cat, f, 'essay', q_txt, None, ans_txt)
            cur_q = ''
            continue

        m_ans = re.match(r'^Jawaban:\s*(.*)', l, re.IGNORECASE)
        if m_ans:
            ans_text = m_ans.group(1).strip()
            if cur_q:
                add_question(cur_cat, f, 'essay', cur_q, None, ans_text)
                cur_q = ''
        elif '?' in l or l.endswith('!'):
            cur_q = l
        elif not cur_q:
            cur_q = l
        else:
            cur_q += ' ' + l

# ==========================================
# PARSER 10: Basis Data.docx
# ==========================================
def parse_basis_data(base_dir):
    f = 'Basis Data.docx'
    p = os.path.join(base_dir, 'Basis Data', f)
    lines = get_paragraphs(p)
    
    for l in lines[1:7]:
        m_ans = re.search(r'Jawaban:\s*([a-d])[\.\s]+(.*)', l, re.IGNORECASE)
        ans = ''
        exp = ''
        l_content = l
        if m_ans:
            ans = m_ans.group(1).upper()
            exp = m_ans.group(2).strip()
            l_content = l[:m_ans.start()].strip()
        q_t, opts = parse_inline_mcq(l_content)
        add_question('Basis Data', f, 'mcq', q_t, opts, ans, exp)
        
    cur_q = None
    cur_opts = []
    for l in lines[7:]:
        if 'Hubungi Kami' in l:
            continue
        m_kj = re.search(r'Kunci Jawaban:\s*([a-d])[\)\.]\s*(.*)', l, re.IGNORECASE)
        if m_kj:
            ans = m_kj.group(1).upper()
            exp = m_kj.group(2).strip()
            if cur_q:
                add_question('Basis Data', f, 'mcq', cur_q, cur_opts, ans, exp)
                cur_q = None
                cur_opts = []
        elif any(k in l for k in ['a)', 'b)', 'c)', 'd)']):
            _, opts = parse_inline_mcq(l, sep=r'\)')
            if opts:
                cur_opts = opts
        else:
            q_clean = re.sub(r'^\.?\s*\d*[\.\)]\s*', '', l).strip()
            if q_clean:
                cur_q = q_clean

# ==========================================
# PARSER 11: JARINGAN DASAR 2.docx
# ==========================================
def parse_jaringan_2(base_dir):
    f = 'JARINGAN DASAR 2.docx'
    p = os.path.join(base_dir, 'Jaringan Komputer Dasar', f)
    lines = get_paragraphs(p)
    
    for l in lines:
        if re.match(r'^\d+[\.\)]?$', l.strip()) or 'SOAL JARINGAN' in l:
            continue
        ans = ''
        exp = ''
        m_ans = re.search(r'Jawaban:\s*([A-D])[\.\s]*(.*?)(?:Penjelasan:\s*(.*))?$', l, re.IGNORECASE)
        l_content = l
        if m_ans:
            ans = m_ans.group(1).upper()
            ans_desc = m_ans.group(2).strip()
            exp = (ans_desc + ' ' + (m_ans.group(3) or '')).strip()
            l_content = l[:m_ans.start()].strip()
            
        q_t, opts = parse_inline_mcq(l_content)
        if opts:
            add_question('Jaringan Komputer Dasar', f, 'mcq', q_t, opts, ans, exp)

# ==========================================
# PARSER 12: jaringan dasar.docx
# ==========================================
def parse_jaringan_5(base_dir):
    f = 'jaringan dasar.docx'
    p = os.path.join(base_dir, 'Jaringan Komputer Dasar', f)
    lines = get_paragraphs(p)
    for l in lines:
        m_ans = re.search(r'Jawaban:\s*([a-d])[\.\s]+(.*)', l, re.IGNORECASE)
        ans = ''
        exp = ''
        l_content = l
        if m_ans:
            ans = m_ans.group(1).upper()
            exp = m_ans.group(2).strip()
            l_content = l[:m_ans.start()].strip()
        q_t, opts = parse_inline_mcq(l_content)
        q_clean = re.sub(r'^\d+[\.\)]\s*', '', q_t)
        add_question('Jaringan Komputer Dasar', f, 'mcq', q_clean, opts, ans, exp)

# ==========================================
# PARSER 13: JARINGAN KOMPUTER.docx
# ==========================================
def parse_jaringan_komputer(base_dir):
    f = 'JARINGAN KOMPUTER.docx'
    p = os.path.join(base_dir, 'Jaringan Komputer Dasar', f)
    lines = get_paragraphs(p)
    
    cur_q = None
    cur_opts = []
    cur_ans = ''
    skip = False
    
    for l in lines:
        if 'Temukan lebih banyak' in l or 'Contoh Soal Tentang' in l:
            skip = True
            continue
        if skip:
            if re.match(r'^\d+[\.\)]', l):
                skip = False
            else:
                continue
                
        # Check if full inline question or numbered line
        m_num = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        if m_num:
            if cur_q and cur_opts:
                add_question('Jaringan Komputer Dasar', f, 'mcq', cur_q, cur_opts, cur_ans)
                cur_q = None
                cur_opts = []
                cur_ans = ''
                
            content = m_num.group(2)
            m_inline_ans = re.search(r'Jawaban:\s*([A-D])', content, re.IGNORECASE)
            if m_inline_ans:
                ans = m_inline_ans.group(1).upper()
                content = content[:m_inline_ans.start()].strip()
                q_t, opts = parse_inline_mcq(content)
                add_question('Jaringan Komputer Dasar', f, 'mcq', q_t, opts, ans)
            else:
                q_t, opts = parse_inline_mcq(content)
                if opts:
                    cur_q = q_t
                    cur_opts = opts
                else:
                    cur_q = content
        else:
            # Not a question line. Check for options and/or answer
            m_ans = re.search(r'Jawaban:\s*([A-D])', l, re.IGNORECASE)
            ans_here = m_ans.group(1).upper() if m_ans else ''
            clean_l = l[:m_ans.start()].strip() if m_ans else l
            
            _, opts = parse_inline_mcq(clean_l)
            if opts:
                cur_opts = opts
            if ans_here:
                cur_ans = ans_here
                if cur_q and cur_opts:
                    add_question('Jaringan Komputer Dasar', f, 'mcq', cur_q, cur_opts, cur_ans)
                    cur_q = None
                    cur_opts = []
                    cur_ans = ''
                    
    if cur_q and cur_opts:
        add_question('Jaringan Komputer Dasar', f, 'mcq', cur_q, cur_opts, cur_ans)

# ==========================================
# PARSER 14: Dasar Web 2.docx
# ==========================================
def parse_dasar_web_2(base_dir):
    f = 'Dasar Web 2.docx'
    p = os.path.join(base_dir, 'Website Dasar', f)
    lines = get_paragraphs(p)
    for l in lines[1:]:
        m_ans = re.search(r'(?:✅\s*)?Jawaban:\s*([A-D])', l, re.IGNORECASE)
        ans = ''
        l_content = l
        if m_ans:
            ans = m_ans.group(1).upper()
            l_content = l[:m_ans.start()].strip()
        q_t, opts = parse_inline_mcq(l_content)
        q_clean = re.sub(r'^\d+[\.\)]\s*', '', q_t)
        add_question('Website Dasar', f, 'mcq', q_clean, opts, ans)

# ==========================================
# PARSER 15: dasar web.docx
# ==========================================
def parse_dasar_web_1(base_dir):
    f = 'dasar web.docx'
    p = os.path.join(base_dir, 'Website Dasar', f)
    lines = get_paragraphs(p)
    
    cur_q = None
    cur_opts = []
    for l in lines:
        if 'Bagian' in l:
            continue
            
        m_ans = re.search(r'(?:✅\s*)?Jawaban:\s*([a-d])[\)\.]\s*(.*?)(?:Pembahasan:\s*(.*))?$', l, re.IGNORECASE)
        if m_ans:
            ans = m_ans.group(1).upper()
            exp = (m_ans.group(2) + ' ' + (m_ans.group(3) or '')).strip()
            if cur_q:
                add_question('Website Dasar', f, 'mcq', cur_q, cur_opts, ans, exp)
                cur_q = None
                cur_opts = []
            continue
            
        m_num = re.match(r'^(\d+)[\.\)]\s*(.*)', l)
        if m_num:
            cur_q = m_num.group(2)
        elif any(k in l for k in ['a)', 'b)', 'c)', 'd)']):
            _, opts = parse_inline_mcq(l, sep=r'\)')
            if opts:
                cur_opts = opts

print("Running all parsers...")
parse_algo_50(base_dir)
parse_algo_2(base_dir)
parse_algo_kuis(base_dir)
parse_algo_dasar(base_dir)
parse_arsitektur_1(base_dir)
parse_arsitektur_2(base_dir)
parse_ai_2(base_dir)
parse_ai_konsep(base_dir)
parse_ai_it_umum(base_dir)
parse_basis_data(base_dir)
parse_jaringan_2(base_dir)
parse_jaringan_5(base_dir)
parse_jaringan_komputer(base_dir)
parse_dasar_web_2(base_dir)
parse_dasar_web_1(base_dir)

print(f"Total questions collected: {len(questions)}")
from collections import Counter
cat_counts = Counter(q['category'] for q in questions)
for cat, count in sorted(cat_counts.items()):
    print(f"  - {cat}: {count}")

with open(r'c:\Users\Raffy\Documents\Materi CTIT IDB v2\questions.json', 'w', encoding='utf-8') as out:
    json.dump(questions, out, indent=2, ensure_ascii=False)
print("Saved to questions.json")
