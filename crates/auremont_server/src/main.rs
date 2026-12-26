use auremont_server::{
    run_server, ServerConfig, DEFAULT_BIND, DEFAULT_MAX_CLIENTS, DEFAULT_TICK_HZ,
};
use std::{env, process::ExitCode};

fn print_usage() {
    eprintln!(
        "Usage: auremont-server [--bind <ip:port>] [--tick-hz <n>] [--max-clients <n>]\n\
         Env:\n  AUREMONT_BIND   Bind address override (default {DEFAULT_BIND})"
    );
}

fn parse_args() -> Result<Option<ServerConfig>, String> {
    let mut cfg = ServerConfig {
        bind: env::var("AUREMONT_BIND")
            .ok()
            .filter(|s| !s.trim().is_empty())
            .unwrap_or_else(|| DEFAULT_BIND.to_owned()),
        tick_hz: DEFAULT_TICK_HZ,
        max_clients: DEFAULT_MAX_CLIENTS,
    };

    let mut args = env::args().skip(1);
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                print_usage();
                return Ok(None);
            }
            "--bind" => {
                let val = args
                    .next()
                    .ok_or_else(|| "--bind requires an <ip:port> argument".to_owned())?;
                cfg.bind = val;
            }
            "--tick-hz" => {
                let val = args
                    .next()
                    .ok_or_else(|| "--tick-hz requires an integer argument".to_owned())?;
                cfg.tick_hz = val
                    .parse::<u32>()
                    .map_err(|_| format!("invalid --tick-hz value: {val:?}"))?;
            }
            "--max-clients" => {
                let val = args
                    .next()
                    .ok_or_else(|| "--max-clients requires an integer argument".to_owned())?;
                cfg.max_clients = val
                    .parse::<usize>()
                    .map_err(|_| format!("invalid --max-clients value: {val:?}"))?;
            }
            other => return Err(format!("unknown argument: {other}")),
        }
    }

    Ok(Some(cfg))
}

fn main() -> ExitCode {
    let cfg = match parse_args() {
        Ok(Some(cfg)) => cfg,
        Ok(None) => return ExitCode::SUCCESS,
        Err(msg) => {
            eprintln!("[auremont-server] {msg}");
            print_usage();
            return ExitCode::from(2);
        }
    };

    if let Err(err) = run_server(cfg) {
        eprintln!("[auremont-server] fatal: {err}");
        return ExitCode::FAILURE;
    }
    ExitCode::SUCCESS
}
