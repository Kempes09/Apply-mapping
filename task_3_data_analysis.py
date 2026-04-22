
import csv
from collections import defaultdict

def read_iot_traffic(filename):
   
    records = []
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.lower().startswith('ts'):
                continue

            parts = [p.strip() for p in line.split(',')]
            if len(parts) < 7:
                continue

            ts = parts[0]
            src_ip = parts[1]
            device_id = src_ip
            dst_ip = parts[3]
            dst_port = parts[4]
            proto = parts[5]
            try:
                bytes_count = int(parts[6])
            except ValueError:
                continue

            records.append({
                'ts': ts,
                'device_id': device_id,
                'src_ip': src_ip,
                'dst_ip': dst_ip,
                'dst_port': dst_port,
                'proto': proto,
                'bytes': bytes_count
            })
    return records

def compute_device_summary(records):
    devices = defaultdict(lambda: {
        'flows': 0,
        'dst_ips': set(),
        'dst_ports': set(),
        'total_bytes': 0
    })

    for r in records:
        did = r['device_id']
        devices[did]['flows'] += 1
        devices[did]['dst_ips'].add(r['dst_ip'])
        devices[did]['dst_ports'].add(r['dst_port'])
        devices[did]['total_bytes'] += r['bytes']

    summary = {}
    for did, vals in devices.items():
        flows = vals['flows']
        total_bytes = vals['total_bytes']
        summary[did] = {
            'device_id': did,
            'total_flows': flows,
            'unique_dst_ips': len(vals['dst_ips']),
            'unique_dst_ports': len(vals['dst_ports']),
            'total_bytes': total_bytes,
            'avg_bytes_per_flow': round(total_bytes / flows, 2) if flows > 0 else 0
        }
    return summary

def compute_flags(summary):
    flags = {}
    for did, s in summary.items():
        flags[did] = {
            'device_id': did,
            'port_scan_flag': 1 if s['unique_dst_ports'] >= 20 else 0,
            'high_fanout_flag': 1 if s['unique_dst_ips'] >= 30 else 0,
            'high_volume_flag': 1 if s['total_bytes'] >= 2_000_000 else 0
        }
    return flags

def write_device_summary(filename, summary):
    fields = ['device_id','total_flows','unique_dst_ips','unique_dst_ports','total_bytes','avg_bytes_per_flow']
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for s in sorted(summary.values(), key=lambda x: x['device_id']):
            writer.writerow(s)

def write_flags(filename, flags):
    fields = ['device_id','port_scan_flag','high_fanout_flag','high_volume_flag']
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for s in sorted(flags.values(), key=lambda x: x['device_id']):
            writer.writerow(s)

def main():
    print("=" * 60)
    print("IoT TRAFFIC ANALYSIS")
    print("=" * 60)

    data = read_iot_traffic('iot_traffic.csv')
    print(f"Loaded {len(data)} records")

    summary = compute_device_summary(data)
    flags = compute_flags(summary)

    write_device_summary('device_summary.csv', summary)
    write_flags('flags.csv', flags)

    print("\nDEVICE SUMMARY:")
    print(f"{'Device':<18}{'Flows':<10}{'IPs':<10}{'Ports':<10}{'Bytes':<12}{'Avg/Flow':<12}")
    print("-" * 60)
    for s in sorted(summary.values(), key=lambda x: x['device_id']):
        print(f"{s['device_id']:<18}{s['total_flows']:<10}{s['unique_dst_ips']:<10}"
              f"{s['unique_dst_ports']:<10}{s['total_bytes']:<12}{s['avg_bytes_per_flow']:<12}")

    print("\nFLAGS:")
    print(f"{'Device':<18}{'Scan':<8}{'Fanout':<10}{'Volume':<8}")
    print("-" * 40)
    for f in sorted(flags.values(), key=lambda x: x['device_id']):
        print(f"{f['device_id']:<18}{f['port_scan_flag']:<8}{f['high_fanout_flag']:<10}{f['high_volume_flag']:<8}")

    print("\nAnalysis complete. Output files written:")
    print("- device_summary.csv")
    print("- flags.csv")

if __name__ == "__main__":
    main()
