"""Applique des ajouts de documentation et de commentaires sans changer la logique.

Usage: python tools/eblg443_apply.py --check
       python tools/eblg443_apply.py --apply
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
ROOT = Path.cwd()

FILES = [Path('docs/KALIP_HARITASI.md')] + [Path('docs/diagrams') / n for n in (
    'factory_sequence.mmd', 'adapter_sequence.mmd', 'strategy_sequence.mmd', 'observer_sequence.mmd'
)]
ROLES = {
    'patterns/factory_method.py': {
        'BookCreator': 'Factory Method — Creator: yaratma sözleşmesi ve ortak hazırlama akışı.',
        'PhysicalBookCreator': 'Factory Method — ConcreteCreator: PhysicalBook üretir.',
        'EBookCreator': 'Factory Method — ConcreteCreator: EBook üretir.',
        'AudioBookCreator': 'Factory Method — ConcreteCreator: AudioBook üretir.',
    },
    'patterns/strategy.py': {
        'PenaltyStrategy': 'Strategy — Strategy: ceza hesaplama arayüzü.',
        'StudentPenalty': 'Strategy — ConcreteStrategy: öğrenci cezası.',
        'TeacherPenalty': 'Strategy — ConcreteStrategy: öğretmen cezası.',
        'StandardPenalty': 'Strategy — ConcreteStrategy: standart üye cezası.',
        'PenaltyCalculator': 'Strategy — Context: seçilebilir strateji ile hesaplar.',
    },
    'patterns/observer.py': {
        'Subject': 'Observer — Subject: abonelik ve yayın sözleşmesi.',
        'Observer': 'Observer — Observer: update sözleşmesi.',
        'BookAvailabilitySubject': 'Observer — ConcreteSubject: kitap kullanılabilirliği yayıncısı.',
        'MemberObserver': 'Observer — ConcreteObserver: rezervasyon için bildirim.',
    },
    'patterns/adapter.py': {
        'BookDataProvider': 'Adapter — Target: ortak kitap arama ve içe aktarma arayüzü.',
        'GoogleBooksAdapter': 'Adapter — Adapter: Google Books verisini dönüştürür.',
    },
    'patterns/open_library_adapter.py': {
        'OpenLibraryAdapter': 'Adapter — Adapter: Open Library verisini dönüştürür.',
    },
}


def comment_roles(source, roles):
    result = source
    for klass, comment in roles.items():
        marker = '# GoF role: ' + comment
        pattern = re.compile(r'(?m)^(class\s+' + re.escape(klass) + r'\s*\([^\n]*\)\s*:|class\s+' + re.escape(klass) + r'\s*:)')
        matches = list(pattern.finditer(result))
        if len(matches) != 1:
            print(f'  Ignoré: {klass} (déclaration absente ou ambiguë)')
            continue
        match = matches[0]
        before = result[:match.start()]
        if marker in before.splitlines()[-3:]:
            continue
        result = before + marker + '\n' + result[match.start():]
    return result


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--check', action='store_true', help='Liste les modifications proposées')
    group.add_argument('--apply', action='store_true', help='Applique les changements')
    args = parser.parse_args()
    if not (ROOT / 'patterns').is_dir() or not (ROOT / 'docs').is_dir():
        raise SystemExit('Exécuter depuis la racine du projet (où sont patterns/ et docs/).')
    updates = {}
    for rel in FILES:
        source = BUNDLE / rel
        target = ROOT / rel
        if target.exists():
            if target.read_bytes() != source.read_bytes():
                print(f'À conserver (fichier déjà présent): {rel} — comparer manuellement')
            continue
        updates[rel] = source.read_bytes()
    rel = Path('docs/TASARIM_KALIPLARI.md')
    original = (ROOT / rel).read_text(encoding='utf-8')
    link = '[Kalıp Haritası — özet tablo ve sıralama diyagramları](KALIP_HARITASI.md)'
    if link not in original:
        lines = original.splitlines(keepends=True)
        insert_at = 1
        lines.insert(insert_at, '\n' + link + '\n')
        updates[rel] = ''.join(lines).encode('utf-8')
    for filename, roles in ROLES.items():
        rel = Path(filename)
        path = ROOT / rel
        if not path.exists():
            print(f'Fichier absent, ignoré: {rel}')
            continue
        original = path.read_text(encoding='utf-8')
        updated = comment_roles(original, roles)
        if updated != original:
            updates[rel] = updated.encode('utf-8')
    print(f'{len(updates)} fichier(s) à créer / modifier :')
    for rel in updates:
        print(' ', rel)
    if args.check:
        print('Contrôle uniquement : aucun fichier modifié.')
        return
    for rel, content in updates.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            backup = target.with_name(target.name + '.eblg443-backup')
            if backup.exists():
                raise SystemExit(f'Sauvegarde déjà présente : {backup} (arrêt pour éviter un écrasement)')
            shutil.copy2(target, backup)
        target.write_bytes(content)
    print('Terminé. Contrôler git diff et supprimer les backups APRÈS validation.')


if __name__ == '__main__':
    main()
