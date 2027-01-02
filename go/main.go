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
	"time"
)

type FileRecord struct {
	SHA256  string `json:"sha256"`
	Size    int64  `json:"size"`
	ModTime string `json:"mod_time_utc"`
}

type Report struct {
	TimestampUTC string   `json:"timestamp_utc"`
	Directory    string   `json:"directory"`
	Added        []string `json:"added"`
	Modified     []string `json:"modified"`
	Deleted      []string `json:"deleted"`
	IsClean      bool     `json:"is_clean"`
}

var ignoreDirs = map[string]bool{
	".git":        true,
	"__pycache__": true,
	".venv":       true,
	"node_modules": true,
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

func scanDirectory(root string) (map[string]FileRecord, error) {
	records := make(map[string]FileRecord)
	err := filepath.WalkDir(root, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() {
			if ignoreDirs[d.Name()] {
				return filepath.SkipDir
			}
			return nil
		}
		rel, err := filepath.Rel(root, path)
		if err != nil {
			return err
		}
		info, err := d.Info()
		if err != nil {
			return err
		}
		sum, err := hashFile(path)
		if err != nil {
			return err
		}
		records[filepath.ToSlash(rel)] = FileRecord{
			SHA256:  sum,
			Size:    info.Size(),
			ModTime: info.ModTime().UTC().Format(time.RFC3339),
		}
		return nil
	})
	return records, err
}

func writeJSON(path string, v any) error {
	data, err := json.MarshalIndent(v, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, data, 0644)
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "Usage: go run main.go <init|verify> [--dir path] [--baseline file]")
		os.Exit(1)
	}

	subcmd := os.Args[1]
	fs := flag.NewFlagSet(subcmd, flag.ExitOnError)
	dir := fs.String("dir", "../examples", "Directory to scan")
	baseline := fs.String("baseline", "baseline.json", "Baseline JSON file")
	_ = fs.Parse(os.Args[2:])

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
