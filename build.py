"""Rebuild index.html and every route page after editing wedding.json, wedding-bride.json or template.html:  python3 build.py"""
import copy
import html
import json
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
template = open('template.html', encoding='utf-8').read()


def load(path):
    data = json.load(open(path, encoding='utf-8'))
    return data, data.pop('routes', {})


def build(path, data, prefix=''):
    baked = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    frag = template.replace('__WEDDING_JSON__', baked)
    frag = frag.replace('__PAGE_TITLE__', html.escape(data['meta']['pageTitle']))
    # route pages live in subfolders, so point their assets back at the site root
    frag = frag.replace('"assets/', f'"{prefix}assets/')
    head, body = frag.split('</style>', 1)
    if os.path.dirname(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + head + '</style>\n</head>\n<body>\n' + body + '\n</body>\n</html>\n')
    print(path, 'rebuilt')


def build_routes(wedding, routes):
    events = {ev['id']: ev for ev in wedding['screens']['events']['items']}
    for route, ids in routes.items():
        data = copy.deepcopy(wedding)
        data['route'] = route
        data['screens']['events']['items'] = [events[i] for i in ids]
        build(f'{route}/index.html', data, '../' * len(route.split('/')))


# groom's side: the home page plus its routes; bride's side: routes only
groom, groom_routes = load('wedding.json')
build('index.html', groom)
build_routes(groom, groom_routes)
build_routes(*load('wedding-bride.json'))
