//! Experimental read-only Linux metrics. No signals, tuning or privileged writes.
use std::{fs, io, path::Path};

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub struct CpuTimes {
    pub total: u64,
    pub idle: u64,
}

pub fn cpu_times(text: &str) -> Result<CpuTimes, String> {
    let mut tokens = text
        .lines()
        .next()
        .ok_or("missing CPU line")?
        .split_whitespace();
    if tokens.next() != Some("cpu") {
        return Err("missing aggregate CPU".into());
    }
    let fields: Vec<u64> = tokens
        .take(8)
        .map(|v| v.parse().map_err(|_| "invalid CPU counter".to_string()))
        .collect::<Result<_, _>>()?;
    if fields.len() < 4 {
        return Err("incomplete CPU counters".into());
    }
    let total = fields
        .iter()
        .try_fold(0_u64, |sum, value| sum.checked_add(*value))
        .ok_or("CPU total overflow")?;
    let idle = fields[3]
        .checked_add(*fields.get(4).unwrap_or(&0))
        .ok_or("idle overflow")?;
    Ok(CpuTimes { total, idle })
}

pub fn cpu_percent(previous: CpuTimes, current: CpuTimes) -> Option<f64> {
    let total = current.total.checked_sub(previous.total)?;
    let idle = current.idle.checked_sub(previous.idle)?;
    if total == 0 || idle > total {
        return None;
    }
    Some((total - idle) as f64 * 100.0 / total as f64)
}

#[derive(Debug, PartialEq, Eq)]
pub struct Memory {
    pub total: u64,
    pub available: u64,
}
pub fn memory(text: &str) -> Result<Memory, String> {
    let field = |name: &str| -> Result<u64, String> {
        let line = text
            .lines()
            .find(|s| s.starts_with(name))
            .ok_or_else(|| format!("missing {name}"))?;
        let mut parts = line.split_whitespace().skip(1);
        let n: u64 = parts
            .next()
            .ok_or("missing value")?
            .parse()
            .map_err(|_| "invalid memory")?;
        if parts.next() != Some("kB") {
            return Err("unknown memory unit".into());
        }
        n.checked_mul(1024).ok_or_else(|| "memory overflow".into())
    };
    let total = field("MemTotal:")?;
    let available = field("MemAvailable:")?;
    if total == 0 || available > total {
        return Err("invalid memory availability".into());
    }
    Ok(Memory { total, available })
}

#[derive(Debug, PartialEq, Eq, Clone)]
pub struct Process {
    pub pid: u32,
    pub start_ticks: u64,
    pub name: String,
    pub ticks: u64,
    pub rss_pages: u64,
}
pub fn process(text: &str) -> Result<Process, String> {
    let left = text.find('(').ok_or("missing comm")?;
    let right = text.rfind(')').ok_or("missing comm end")?;
    if right <= left {
        return Err("invalid comm".into());
    }
    let pid = text[..left].trim().parse().map_err(|_| "invalid pid")?;
    let fields: Vec<&str> = text[right + 1..].split_whitespace().collect();
    let number = |i: usize| -> Result<u64, String> {
        fields
            .get(i)
            .ok_or("short stat")?
            .parse()
            .map_err(|_| "invalid stat counter".into())
    };
    let ticks = number(11)?
        .checked_add(number(12)?)
        .ok_or("process ticks overflow")?;
    let rss: i64 = fields
        .get(21)
        .ok_or("missing RSS")?
        .parse()
        .map_err(|_| "invalid RSS")?;
    Ok(Process {
        pid,
        start_ticks: number(19)?,
        name: text[left + 1..right].to_string(),
        ticks,
        rss_pages: rss.max(0) as u64,
    })
}

pub fn process_percent(
    previous: &Process,
    current: &Process,
    seconds: f64,
    hz: u64,
) -> Option<f64> {
    if previous.pid != current.pid
        || previous.start_ticks != current.start_ticks
        || !seconds.is_finite()
        || seconds <= 0.0
        || hz == 0
    {
        return None;
    }
    Some(current.ticks.checked_sub(previous.ticks)? as f64 * 100.0 / hz as f64 / seconds)
}

pub fn processes(root: &Path) -> io::Result<(Vec<Process>, usize)> {
    let mut result = Vec::new();
    let mut skipped = 0;
    for entry in fs::read_dir(root)? {
        let entry = match entry {
            Ok(v) => v,
            Err(_) => {
                skipped += 1;
                continue;
            }
        };
        let name = entry.file_name();
        let name = name.to_string_lossy();
        if name.is_empty() || !name.chars().all(|c| c.is_ascii_digit()) {
            continue;
        }
        match fs::read_to_string(entry.path().join("stat"))
            .ok()
            .and_then(|s| process(&s).ok())
        {
            Some(p) => result.push(p),
            None => skipped += 1,
        }
    }
    result.sort_by_key(|p| p.pid);
    Ok((result, skipped))
}

/// JSON string encoding without dependencies, including control characters.
pub fn json_string(value: &str) -> String {
    let mut out = String::from("\"");
    for ch in value.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if c < '\u{20}' => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    fn stat(start: u64, ticks: u64) -> String {
        let mut f = vec!["0".to_string(); 22];
        f[0] = "S".into();
        f[11] = ticks.to_string();
        f[12] = "2".into();
        f[19] = start.to_string();
        f[21] = "8".into();
        format!("42 (name ) with spaces) {}", f.join(" "))
    }
    #[test]
    fn cpu_guest_not_double_counted() {
        assert_eq!(
            cpu_times("cpu 10 1 4 80 5 0 0 0 3 1").unwrap(),
            CpuTimes {
                total: 100,
                idle: 85
            }
        );
    }
    #[test]
    fn cpu_delta() {
        assert_eq!(
            cpu_percent(
                CpuTimes {
                    total: 100,
                    idle: 70
                },
                CpuTimes {
                    total: 200,
                    idle: 130
                }
            ),
            Some(40.0)
        );
    }
    #[test]
    fn cpu_reset() {
        assert_eq!(
            cpu_percent(
                CpuTimes {
                    total: 100,
                    idle: 80
                },
                CpuTimes {
                    total: 50,
                    idle: 40
                }
            ),
            None
        );
    }
    #[test]
    fn invalid_cpu() {
        for s in ["", "cpu 1 2", "cpu bad 2 3 4", "cpu0 1 2 3 4"] {
            assert!(cpu_times(s).is_err());
        }
    }
    #[test]
    fn memory_units() {
        assert_eq!(
            memory("MemTotal: 1000 kB\nMemAvailable: 300 kB").unwrap(),
            Memory {
                total: 1024000,
                available: 307200
            }
        );
    }
    #[test]
    fn memory_missing() {
        assert!(memory("MemTotal: 1000 kB\nMemFree: 3 kB").is_err());
    }
    #[test]
    fn memory_invalid() {
        assert!(memory("MemTotal: 100 kB\nMemAvailable: 200 kB").is_err());
    }
    #[test]
    fn stat_spaces() {
        let p = process(&stat(123, 12)).unwrap();
        assert_eq!(
            (p.pid, p.start_ticks, p.ticks, p.rss_pages),
            (42, 123, 14, 8)
        );
        assert_eq!(p.name, "name ) with spaces");
    }
    #[test]
    fn stat_short() {
        assert!(process("42 (bad) S 0").is_err());
    }
    #[test]
    fn reused_pid() {
        let p = process(&stat(123, 12)).unwrap();
        let q = process(&stat(124, 212)).unwrap();
        assert_eq!(process_percent(&p, &q, 1.0, 100), None);
    }
    #[test]
    fn process_delta() {
        let p = process(&stat(123, 12)).unwrap();
        let q = process(&stat(123, 212)).unwrap();
        assert_eq!(process_percent(&p, &q, 1.0, 100), Some(200.0));
    }
    #[test]
    fn escaped_json() {
        assert_eq!(json_string("a\"\n\\\u{01}ع"), "\"a\\\"\\n\\\\\\u0001ع\"");
    }
    #[test]
    fn real_reads() {
        assert!(cpu_times(&fs::read_to_string("/proc/stat").unwrap()).is_ok());
        assert!(memory(&fs::read_to_string("/proc/meminfo").unwrap()).is_ok());
        let (ps, _) = processes(Path::new("/proc")).unwrap();
        assert!(ps.iter().any(|p| p.pid == std::process::id()));
    }
}
