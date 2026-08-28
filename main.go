package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
)

type Data struct {
	Name          string `json:"name"`
	Language      string `json:"language"`
	Accessibility string `json:"accessibility"`
	Quality       string `json:"quality"`
	Tests         string `json:"tests"`
}

// GenerateTable accepts JSON input and writes the formatted string table to w
func GenerateTable(input string, w io.Writer) error {
	var items []Data
	if err := json.Unmarshal([]byte(input), &items); err != nil {
		return fmt.Errorf("invalid json: %w", err)
	}

	columns := []string{"name", "language", "accessibility", "quality", "tests"}

	rows := make([][]string, len(items))
	for i, item := range items {
		rows[i] = []string{
			item.Name,
			item.Language,
			valueOrDefault(item.Accessibility, "*"),
			valueOrDefault(item.Quality, "*"),
			valueOrDefault(item.Tests, "*"),
		}
	}

	widths := make([]int, len(columns))
	for i, col := range columns {
		widths[i] = len(col)
		for _, row := range rows {
			if len(row[i]) > widths[i] {
				widths[i] = len(row[i])
			}
		}
	}

	// Top border: uses '+' on ends
	printBorder(w, widths, "-", "+")

	printRow(w, columns, widths)

	// Header separator: uses '|' everywhere
	printBorder(w, widths, "~", "|")

	for _, row := range rows {
		printRow(w, row, widths)
	}

	// Bottom border: uses '+' on ends
	printBorder(w, widths, "-", "+")

	return nil
}
func valueOrDefault(val, fallback string) string {
	if val != "" {
		return val
	}
	return fallback
}

func printRow(w io.Writer, values []string, widths []int) {
	for i, val := range values {
		fmt.Fprintf(w, "| %-*s ", widths[i], val)
	}

	fmt.Fprintln(w, "|")
}

func printBorder(w io.Writer, widths []int, char string, out string) {
	var sb strings.Builder

	for i, w := range widths {
		if i == 0 {
			sb.WriteString(out)
		} else {
			sb.WriteString("|")
		}

		sb.WriteString(strings.Repeat(char, w+2))
	}
	sb.WriteString(out)
	fmt.Fprintln(w, sb.String())
}

func fetch(url string) string {
	resp, err := http.Get(url)
	if err != nil {
		return ""
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return ""
	}
	return string(body)
}

// func main() {
// 	jsonURL := "https://riddle.jankari.tech/dcc54f55-5eff-485a-82c6-d682c9a285da?id=12700100000&first_name=artur&last_name=test&type=json"
// 	textURL := "https://riddle.jankari.tech/dcc54f55-5eff-485a-82c6-d682c9a285da?id=12700100000&first_name=artur&last_name=test&type=text"

// 	jsonOutput := fetch(jsonURL)
// 	expectedText := fetch(textURL)

// 	if jsonOutput == "" || expectedText == "" {
// 		log.Fatal("skipping remote fetch test: unable to retrieve data")
// 		return
// 	}

// 	var generatedResult strings.Builder
// 	if err := GenerateTable(jsonOutput, &generatedResult); err != nil {
// 		log.Fatalf("unexpected error: %v", err)
// 		return
// 	}

// 	actualText := generatedResult.String()

// 	if strings.TrimSpace(actualText) == strings.TrimSpace(expectedText) {
// 		fmt.Println(actualText)
// 		fmt.Println("MATCH: GenerateTable output matches the target result exactly!")
// 	} else {
// 		log.Fatal("MISMATCH:\n--- EXPECTED ---\n%s\n--- GENERATED ---\n%s", expectedText, actualText)
// 	}
// }
