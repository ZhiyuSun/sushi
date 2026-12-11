#!/usr/bin/env python3
"""用 MiniMax 音色设计生成中年、老年苏轼的声音，写回 voice/voices.json。
每个音色约 3 美元。需要环境变量 MINIMAX_API_KEY。
"""
import json, os, sys, urllib.request

KEY = os.environ.get('MINIMAX_API_KEY') or sys.exit('请先设置环境变量 MINIMAX_API_KEY')
D = {
    'mid': ('一位四十多岁的中国男性文人，声音醇厚温和、略带沙哑，从容豁达，带着历经风雨后的淡然与幽默，用标准普通话缓缓吟诵古诗词，语速舒缓，富有韵味。', '一蓑烟雨任平生。'),
    'old': ('一位六十多岁的中国老年男性，声音苍老、略带沙哑和气息声，但温暖通透、带着淡淡笑意，像一位历尽沧桑后释然的老人，用标准普通话非常缓慢地吟诵古诗，字字清晰。', '问汝平生功业，黄州惠州儋州。'),
}
voices = json.load(open('voice/voices.json', encoding='utf-8'))
for k, (prompt, preview) in D.items():
    req = urllib.request.Request('https://api.minimaxi.com/v1/voice_design', data=json.dumps({'prompt': prompt, 'preview_text': preview}).encode(),
                                 headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    print(k, r.get('base_resp'), r.get('voice_id'))
    if r.get('voice_id'): voices[k] = r['voice_id']
json.dump(voices, open('voice/voices.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
