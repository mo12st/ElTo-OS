use elto_core::{cpu_times, json_string, memory, processes};
use std::{env, fs, path::Path, process::ExitCode};

fn run() -> Result<(), String> {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.is_empty() || args == ["--help"] {
        println!("elto-native status|processes [--json]\nExperimental read-only Rust core. Not a replacement for elto diagnostics/hardware yet.");
        return Ok(());
    }
    if args.len() > 2 || (args.len() == 2 && args[1] != "--json") {
        return Err("Use status|processes [--json]".into());
    }
    match args[0].as_str() {
        "status" => {
            let mem = fs::read_to_string("/proc/meminfo")
                .map_err(|e| e.to_string())
                .and_then(|v| memory(&v));
            let cpu = fs::read_to_string("/proc/stat")
                .map_err(|e| e.to_string())
                .and_then(|v| cpu_times(&v));
            let mem = match mem {
                Ok(m) => format!("{{\"total\":{},\"available\":{}}}", m.total, m.available),
                Err(e) => format!("{{\"unavailable\":{}}}", json_string(&e)),
            };
            let cpu = match cpu {
                Ok(c) => format!("{{\"total_ticks\":{},\"idle_ticks\":{}}}", c.total, c.idle),
                Err(e) => format!("{{\"unavailable\":{}}}", json_string(&e)),
            };
            let kernel = fs::read_to_string("/proc/sys/kernel/osrelease")
                .ok()
                .map(|v| json_string(v.trim()))
                .unwrap_or("null".into());
            let live = fs::read_to_string("/proc/cmdline")
                .ok()
                .map(|v| v.contains("archisobasedir="))
                .map(|v| v.to_string())
                .unwrap_or("null".into());
            println!("{{\"schema\":1,\"experimental\":true,\"kernel\":{kernel},\"live_session\":{live},\"memory_bytes\":{mem},\"cpu\":{cpu},\"boundary\":\"Read-only. Raw cumulative CPU counters, not utilization from one sample.\"}}");
        }
        "processes" => {
            let (list, skipped) = processes(Path::new("/proc")).map_err(|e| e.to_string())?;
            let rows:Vec<String>=list.iter().map(|p|format!("{{\"pid\":{},\"start_ticks\":{},\"name\":{},\"cpu_ticks\":{},\"rss_pages\":{}}}",p.pid,p.start_ticks,json_string(&p.name),p.ticks,p.rss_pages)).collect();
            println!("{{\"schema\":1,\"experimental\":true,\"skipped\":{skipped},\"processes\":[{}],\"boundary\":\"Read-only snapshot. RSS is in pages, not bytes. No process termination.\"}}",rows.join(","));
        }
        _ => return Err("Unknown command; use status|processes [--json]".into()),
    }
    Ok(())
}
fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("{e}");
            ExitCode::from(2)
        }
    }
}
