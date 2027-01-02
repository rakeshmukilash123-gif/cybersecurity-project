package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"sort"
)

type FileRecord struct {
	SHA256 string `json:"sha256"`
	Size   int64  `json:"size"`
}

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
		current, err := scanDirectory(*dir)
		if err != nil {
			fmt.Fprintf(os.Stderr, "Scan error: %v\n", err)
			os.Exit(1)
		}
		compareBaselines(base, current)

	default:
		fmt.Fprintf(os.Stderr, "Unknown subcommand: %s\n", subcmd)
		os.Exit(1)
	}
}

func scanDirectory(root string) (map[string]FileRecord, error) {
	records := make(map[string]FileRecord)
	err := filepath.WalkDir(root, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() {
			return nil
		}
		if d.Type()&os.ModeSymlink != 0 {
			return nil
		}
		info, err := d.Info()
		if err != nil {
			return err
		}
		hash, err := hashFile(path)
		if err != nil {
			return err
		}
		rel, err := filepath.Rel(root, path)
		if err != nil {
			return err
		}
		records[filepath.ToSlash(rel)] = FileRecord{
			SHA256: hash,
			Size:   info.Size(),
		}
		return nil
	})
	return records, err
}

func hashFile(path string) (string, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()

	h := sha256.New()
	if _, err := io.Copy(h, f); err != nil {
		return "", err
	}
	return hex.EncodeToString(h.Sum(nil)), nil
}

func writeJSON(path string, records map[string]FileRecord) error {
	data, err := json.MarshalIndent(records, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, data, 0600)
}

func compareBaselines(base, current map[string]FileRecord) {
	var added, modified, removed []string
	for k, cur := range current {
		prev, ok := base[k]
		if !ok {
			added = append(added, k)
		} else if prev.SHA256 != cur.SHA256 || prev.Size != cur.Size {
			modified = append(modified, k)
		}
	}
	for k := range base {
		if _, ok := current[k]; !ok {
			removed = append(removed, k)
		}
	}
	sort.Strings(added)
	sort.Strings(modified)
	sort.Strings(removed)

	fmt.Printf("Added: %v\nModified: %v\nRemoved: %v\n", added, modified, removed)
}
