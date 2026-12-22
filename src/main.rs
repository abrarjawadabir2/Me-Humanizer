use std::io::{self, Read, Write};

const RULES: &[(&str, &str)] = &[
    ("in order to", "consider: to"),
    ("at this point in time", "consider: now"),
    ("due to the fact that", "consider: because"),
    ("in the event that", "consider: if"),
    ("a total of", "possible redundancy"),
    ("it is important to note that", "possible filler"),
    ("plays a pivotal role", "consider a precise claim"),
    ("in today's fast-paced world", "consider a specific context"),
];

fn word(c: char) -> bool { c.is_alphanumeric() || c == '_' }
fn contains_phrase(text: &str, phrase: &str) -> bool {
    let lower = text.to_lowercase();
    lower.match_indices(phrase).any(|(start, matched)| {
        !lower[..start].chars().next_back().map_or(false, word)
        && !lower[start + matched.len()..].chars().next().map_or(false, word)
    })
}
fn has_single_quote(line: &str, editing: bool) -> bool {
    let mut chars = line.chars().peekable();
    let mut after_letter = false;
    while let Some(c) = chars.next() {
        // Only check mode may look past an apostrophe between letters.
        if matches!(c, '\'' | '’')
            && (editing || !after_letter || !chars.peek().map_or(false, |c| c.is_alphabetic()))
        {
            return true;
        }
        after_letter = c.is_alphabetic();
    }
    false
}
fn protected(line: &str, editing: bool) -> bool {
    let trim = line.trim_start();
    line.starts_with("    ") || line.starts_with('\t')
        || trim.starts_with(['#', '>', '|', '[', '<'])
        || trim.starts_with("- ") || trim.starts_with("* ") || trim.starts_with("+ ")
        || trim.split_once(". ").map_or(false, |(a, _)| !a.is_empty() && a.chars().all(|c| c.is_ascii_digit()))
        || line.contains(['`', '"', '“', '”', '‘']) || has_single_quote(line, editing)
        || line.contains("://") || line.contains("](") || line.contains("][")
}
fn fix(line: &str) -> String {
    let mut out = String::new();
    let mut chars = line.chars().peekable();
    while let Some(c) = chars.next() {
        if c != ' ' { out.push(c); continue; }
        let mut count = 1;
        while chars.peek() == Some(&' ') { chars.next(); count += 1; }
        let prev = out.chars().next_back();
        let next = chars.peek().copied();
        let inner = prev.map_or(false, |c| !c.is_whitespace()) && next.map_or(false, |c| !c.is_whitespace());
        if inner { out.push(' '); } else { out.extend(std::iter::repeat(' ').take(count)); }
    }
    out
}
fn process(text: &str, editing: bool) -> String {
    let mut result = String::new();
    let mut fence: Option<&str> = None;
    for (index, line) in text.split_inclusive('\n').enumerate() {
        let stripped = line.trim_start();
        let marker = if stripped.starts_with("```") { Some("```") } else if stripped.starts_with("~~~") { Some("~~~") } else { None };
        if let Some(mark) = marker {
            if fence == Some(mark) { fence = None; } else if fence.is_none() { fence = Some(mark); }
            if editing { result.push_str(line); }
            continue;
        }
        if fence.is_some() || protected(line, editing) {
            if editing { result.push_str(line); }
            continue;
        }
        if editing { result.push_str(&fix(line)); }
        else {
            let searchable = line.replace('’', "'");
            for (phrase, hint) in RULES {
                if contains_phrase(&searchable, phrase) {
                    result.push_str(&format!("{}\t{}\t{}\n", index + 1, phrase, hint));
                }
            }
        }
    }
    result
}
fn main() -> io::Result<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.iter().any(|a| a == "--help" || a == "-h") {
        println!("me-humanizer [--check|--fix] < draft.txt"); return Ok(());
    }
    if args.len() > 1 || args.iter().any(|a| a != "--fix" && a != "--check") {
        eprintln!("Usage: me-humanizer [--check|--fix]"); std::process::exit(2);
    }
    let mut input = String::new();
    io::stdin().read_to_string(&mut input)?;
    io::stdout().write_all(process(&input, args.first().map_or(false, |a| a == "--fix")).as_bytes())
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn checks_boundaries() {
        assert!(contains_phrase("In order to leave", "in order to"));
        assert!(!contains_phrase("begin order today", "in order to"));
    }
    #[test] fn preserves_code_and_quotes() {
        let text = "```\nfoo  bar\n```\n\"keep  this\"\nEdit  this.\n";
        assert_eq!(process(text, true), "```\nfoo  bar\n```\n\"keep  this\"\nEdit this.\n");
    }
    #[test] fn retains_markdown_breaks() { assert_eq!(process("Keep this  \n", true), "Keep this  \n"); }
    #[test]
    fn preserves_reference_links_and_resumes_on_next_line() {
        for link in ["[In order to appeal][Rule , 4]", "[In order to  appeal][]"] {
            let text = format!("Read  {link} first.\nIn order to apply, read  on.\n");
            assert_eq!(process(&text, true), text.replace("read  on", "read on"));
            assert_eq!(process(&text, false), "2\tin order to\tconsider: to\n");
        }
    }
    #[test]
    fn apostrophes_in_prose() {
        for mark in ["'", "’"] {
            let text = format!("In today{mark}s fast-paced world, the office opens at nine.");
            assert_eq!(process(&text, false), "1\tin today's fast-paced world\tconsider a specific context\n");
            assert_eq!(process(&text, true), text);
        }
    }
    #[test]
    fn apostrophes_keep_protections() {
        for text in [
            "'Don't  leave in order to help.'",
            "‘Don’t  leave in order to help.’",
            "In today's fast-paced world, see https://example.org",
            "Don’t edit `in order to`.",
        ] {
            assert_eq!(process(text, false), "");
            assert_eq!(process(text, true), text);
        }
        assert_eq!(process("Don't  change this.", true), "Don't  change this.");
    }
}
