#!/usr/bin/env python3
"""Bir proje matrisini ns-3.48 ağacı üzerinde çalıştırır.

İstenen starter source dosyasını ns-3/scratch altına kopyalar, bir kez build eder,
sonra her case/run kombinasyonunu --no-build ile çalıştırıp ortak CSV'ye ekler.
"""
from __future__ import annotations
import argparse,json,math,shutil,subprocess
from pathlib import Path
C=299_792_458.0
def friis(freq_ghz): return 20*math.log10(4*math.pi*(freq_ghz*1e9)/C)
def validate_class_calibration(cal):
    status = cal.get("calibration_status")
    if status != "approved":
        raise SystemExit(
            f"Kalibrasyon onaylanmadı: durum={status!r}. "
            "Sınıf onayı bekleniyor."
        )

    valid_groups = cal.get("valid_groups", [])
    minimum = cal.get("minimum_comparable_groups", 4)

    if (
        not isinstance(minimum, int)
        or isinstance(minimum, bool)
        or minimum < 1
    ):
        raise SystemExit("Minimum geçerli ölçüm grubu sayısı hatalı.")

    if (
        not isinstance(valid_groups, list)
        or any(not isinstance(group, str) or not group.strip()
               for group in valid_groups)
    ):
        raise SystemExit("Geçerli ölçüm grubu listesi hatalı.")

    unique_groups = set(valid_groups)
    if len(unique_groups) < minimum:
        raise SystemExit(
            f"Yetersiz geçerli ölçüm grubu: {len(unique_groups)}/{minimum}."
        )

def resolve(value,cal):
    if not isinstance(value,str) or not value.startswith('$'): return value
    m={'$N_TEXTBOOK':cal.get('n_textbook',2.0),'$N_MEDIAN':cal.get('n_median'),
       '$N_Q1':cal.get('n_q1'),'$N_Q3':cal.get('n_q3'),
       '$REF_LOSS':cal.get('reference_loss_db'),
       '$FRIIS_2_4':friis(2.4),'$FRIIS_5':friis(5.0),'$FRIIS_6':friis(6.0)}
    if value not in m: raise KeyError(f'Unknown placeholder {value}')
    if m[value] is None:
        raise SystemExit(f'Kalibrasyon bekleniyor: {value} henüz sınıf tarafından onaylanmadı.')
    return m[value]
def cli_value(v): return '1' if v is True else '0' if v is False else str(v)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo-root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--ns3-root',type=Path,required=True); ap.add_argument('--matrix',type=Path,required=True)
    ap.add_argument('--calibration',type=Path,default=None); ap.add_argument('--output',type=Path,default=None)
    ap.add_argument('--seed', type=int, default=20261005)
    ap.add_argument('--dry-run',action='store_true'); args=ap.parse_args()
    repo=args.repo_root.resolve(); ns3=args.ns3_root.resolve(); matrix=json.loads(args.matrix.read_text())
    if args.calibration:
        cal_path = args.calibration
    else:
        cal_path = repo / 'calibration/class_calibration_v1.json'

    cal = json.loads(cal_path.read_text())

    if 'p0_n' in cal:
        cal = {
            **cal,
            'n_textbook': cal.get('p0_n'),
            'n_median': cal.get('p1_n'),
            'n_q1': cal.get('p2_n'),
            'n_q3': cal.get('p3_n')
        }

    validate_class_calibration(cal)

    # Kalibrasyon eksikse çıktı dosyalarına dokunmadan dur.
    for value in matrix.get('base_args', {}).values():
        resolve(value, cal)

    for case in matrix.get('cases', []):
        for value in case.get('args', {}).values():
            resolve(value, cal)
    if matrix.get('runner','common')!='common':
        raise SystemExit(f"{matrix['project_id']} özel starter kullanır. ns-3.48 içindeki {matrix.get('upstream_example','(see guide)')} örneğinden başlayın ve {matrix.get('starter_guide','docs/ADVANCED_STARTERS.md')} kılavuzunu izleyin. Common runner bilerek durur.")
    source=repo/'ns3'/matrix['source']
    if not source.exists(): raise SystemExit(f'Starter source bulunamadı: {source}')
    target=ns3/'scratch'/source.name; output=(args.output or repo/'results'/f"{matrix['project_id']}_raw.csv").resolve()
    if not args.dry_run:
        output.parent.mkdir(parents=True,exist_ok=True)
        if output.exists():
            raise SystemExit(f'Çıktı dosyası zaten mevcut; üzerine yazılmadı: {output}')
    print(f'Kaynak: {source}'); print(f'ns-3: {ns3}'); print(f'Çıktı: {output}')
    if not args.dry_run:
        shutil.copy2(source,target); subprocess.run(['./ns3','build',f'scratch/{source.stem}'],cwd=ns3,check=True)
    total=len(matrix['cases'])*len(matrix['runs']); done=0
    for case in matrix['cases']:
        merged=dict(matrix.get('base_args',{})); merged.update(case.get('args',{}))
        merged={k:resolve(v,cal) for k,v in merged.items()}
        merged['projectId']=matrix['project_id']; merged['scenarioId']=case['scenario_id']; merged['outputCsv']=str(output); merged['seed']=args.seed
        for run in matrix['runs']:
            done+=1; this=dict(merged); this['run']=run
            argstr=' '.join(f'--{k}={cli_value(v)}' for k,v in this.items())
            spec=f'scratch/{source.stem} {argstr}'; print(f'[{done}/{total}] {spec}')
            if not args.dry_run: subprocess.run(['./ns3','run',spec,'--no-build'],cwd=ns3,check=True)
    return 0
if __name__=='__main__': raise SystemExit(main())
