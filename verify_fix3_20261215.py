import pathlib,re
p=pathlib.Path('article_generator.py');s=p.read_text(encoding='utf-8')
s=s.replace('タイトルでは「スペック」「価格」「注意点」「向く人・向かない人」など本文と一致する切り口を入れてください。','タイトルでは商品固有の性能や場面を具体的に表し、「スペック」「叶える」「使い勝手」「解説」「注意点」「向く人」「価格」などのテンプレ語は使わないでください。')
s=re.sub(r'\s*# ローカルの \.env ファイルがあれば読み込む.*?os\.environ\[key\.strip\(\)\] = val\.strip\(\)\.strip\(\'"\'\)\.strip\("'"'"'"\)','\n        pass',s,flags=re.S)
hooks='''hooks = [
            f"朝の支度が少し軽くなる「{clean_title}」の小さな工夫",
            f"置き場所から考えたい「{clean_title}」のサイズ感",
            f"{noun}の手間を減らす「{clean_title}」の機能",
            f"静かさと速さで選ぶ「{clean_title}」の性能",
            f"毎日使う{noun}だから「{clean_title}」の耐久性",
            f"収納まで含めて考える「{clean_title}」の形",
            f"家族みんなで使える「{clean_title}」の分かりやすさ",
            f"手入れのしやすさで比べる「{clean_title}」",
        ]'''
s=re.sub(r'hooks = \[.*?\n        \]',hooks,s,count=1,flags=re.S)
p.write_text(s,encoding='utf-8')
print('FIX3_DONE')
