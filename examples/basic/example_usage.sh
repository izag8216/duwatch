#!/bin/bash
# Example usage of duwatch commands
# This script demonstrates basic duwatch functionality

set -e

echo "=== duwatch Example Usage ==="
echo ""

# Create a temporary directory for testing
TEST_DIR=$(mktemp -d)
echo "Created test directory: $TEST_DIR"

# Create some test files
mkdir -p "$TEST_DIR/subdir1"
mkdir -p "$TEST_DIR/subdir2"
dd if=/dev/zero of="$TEST_DIR/file1.txt" bs=1M count=10 2>/dev/null
dd if=/dev/zero of="$TEST_DIR/subdir1/file2.txt" bs=1M count=5 2>/dev/null
dd if=/dev/zero of="$TEST_DIR/subdir2/file3.txt" bs=1M count=3 2>/dev/null

echo "Created test files"
echo ""

# Track the directory
echo "1. Track directory"
duwatch track "$TEST_DIR"
echo ""

# Get history (should show 1 record)
echo "2. Show history"
duwatch history "$TEST_DIR" --limit 10
echo ""

# Add more files
echo "3. Add more files"
dd if=/dev/zero of="$TEST_DIR/file4.txt" bs=1M count=2 2>/dev/null
dd if=/dev/zero of="$TEST_DIR/subdir1/file5.txt" bs=1M count=1 2>/dev/null
echo ""

# Track again
echo "4. Track again"
duwatch track "$TEST_DIR"
echo ""

# Show history (should show 2 records)
echo "5. Show history with 2 records"
duwatch history "$TEST_DIR" --limit 10
echo ""

# Show diff
echo "6. Show diff"
duwatch diff "$TEST_DIR" --days 1
echo ""

# Show report
echo "7. Show report"
duwatch report
echo ""

# Show top
echo "8. Show top by size"
duwatch top --limit 5 --by size
echo ""

# Test alert (should pass)
echo "9. Test alert (should pass)"
duwatch alert --threshold 1GB
echo ""

# Test alert (should fail)
echo "10. Test alert (should fail - threshold 10MB)"
duwatch alert --threshold 10MB || echo "Alert triggered as expected"
echo ""

# Cleanup
echo "Cleaning up test directory..."
rm -rf "$TEST_DIR"

echo "=== Example complete ==="
