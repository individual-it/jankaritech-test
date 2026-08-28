package main

import (
	"strings"
	"testing"
)

func TestGenerateTable_MatchRemoteExpected(t *testing.T) {
	jsonURL := "https://riddle.jankari.tech/dcc54f55-5eff-485a-82c6-d682c9a285da?id=12700100000&first_name=artur&last_name=test&type=json"
	textURL := "https://riddle.jankari.tech/dcc54f55-5eff-485a-82c6-d682c9a285da?id=12700100000&first_name=artur&last_name=test&type=text"

	jsonOutput := fetch(jsonURL)
	expectedText := fetch(textURL)

	if jsonOutput == "" || expectedText == "" {
		t.Skip("skipping remote fetch test: unable to retrieve data")
	}

	var generatedResult strings.Builder
	if err := GenerateTable(jsonOutput, &generatedResult); err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	actualText := generatedResult.String()

	if strings.TrimSpace(actualText) == strings.TrimSpace(expectedText) {
		t.Log("MATCH: GenerateTable output matches the target result exactly!")
	} else {
		t.Errorf("MISMATCH:\n--- EXPECTED ---\n%s\n--- GENERATED ---\n%s", expectedText, actualText)
	}
}
