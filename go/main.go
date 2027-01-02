func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "Usage: go run main.go <init|verify> [--dir path] [--baseline file]")
		os.Exit(1)
	}

	subcmd := os.Args[1]
	cmdFlags := flag.NewFlagSet(subcmd, flag.ExitOnError)
	dir := cmdFlags.String("dir", "../examples", "Directory to scan")
	baseline := cmdFlags.String("baseline", "baseline.json", "Baseline JSON file")
	if err := cmdFlags.Parse(os.Args[2:]); err != nil {
		fmt.Fprintf(os.Stderr, "Flag parse error: %v\n", err)
		os.Exit(1)
	}

	switch subcmd {
	case "init":
		records, err := scanDirectory(*dir)
		if err != nil {
			fmt.Fprintf(os.Stderr, "Scan error: %v\n", err)
			os.Exit(1)
		}
		if err := writeJSON(*baseline, records); err != nil {
			fmt.Fprintf(os.Stderr, "Write error: %v\n", err)
			os.Exit(1)
		}
		fmt.Printf("Baseline created: %s (%d files)\n", *baseline, len(records))

	case "verify":
		raw, err := os.ReadFile(*baseline)
		if err != nil {
			fmt.Fprintf(os.Stderr, "Baseline read error: %v\n", err)
			os.Exit(1)
		}
		var base map[string]FileRecord
		if err := json.Unmarshal(raw, &base); err != nil {
			fmt.Fprintf(os.Stderr, "Baseline parse error: %v\n", err)
			os.Exit(1)
		}
		curr, err := scanDirectory(*dir)
		if err != nil {
			fmt.Fprintf(os.Stderr, "Scan error: %v\n", err)
			os.Exit(1)
		}

		added, modified, deleted := []string{}, []string{}, []string{}
		for path, rec := range curr {
			old, ok := base[path]
			if !ok {
				added = append(added, path)
			} else if old.SHA256 != rec.SHA256 {
				modified = append(modified, path)
			}
		}
		for path := range base {
			if _, ok := curr[path]; !ok {
				deleted = append(deleted, path)
			}
		}
		sort.Strings(added)
		sort.Strings(modified)
		sort.Strings(deleted)

		report := Report{
			TimestampUTC: time.Now().UTC().Format(time.RFC3339),
			Directory:    *dir,
			Added:        added,
			Modified:     modified,
			Deleted:      deleted,
			IsClean:      len(added) == 0 && len(modified) == 0 && len(deleted) == 0,
		}
		out, _ := json.MarshalIndent(report, "", "  ")
		fmt.Println(string(out))

	default:
		fmt.Fprintf(os.Stderr, "Unknown command: %s (expected init or verify)\n", subcmd)
		os.Exit(1)
	}
}
