#!/bin/bash
# The OUTER LOOP. Run: ./loop.sh
# Requires Claude Code: npm install -g @anthropic-ai/claude-code

MAX_ATTEMPTS=8
FEEDBACK=""
PREV_FAILS=""
LOG="loop_log.txt"

echo "=== Loop started $(date) ===" > "$LOG"

for i in $(seq 1 "$MAX_ATTEMPTS"); do
  echo ""
  echo "================ Attempt $i / $MAX_ATTEMPTS ================"
  echo "--- Attempt $i ---" >> "$LOG"

  # 1. ACT — invoke the agent with the goal (+ last round's failures)
  claude -p "Read GOAL.md and complete it. $FEEDBACK" \
    --allowedTools "Read,Write,Edit,Bash(python3*),Bash(head*),Bash(wc*)" \
    2>&1 | tee -a "$LOG"

  # 2. VERIFY — run the checks the agent cannot touch
  RESULT=$(python3 validate.py 2>&1)
  STATUS=$?
  echo "$RESULT"
  echo "$RESULT" >> "$LOG"

  # 3. DECIDE — machine-checkable definition of done
  if [ "$STATUS" -eq 0 ]; then
    echo ""
    echo "DONE in $i attempt(s). See $LOG for the full trajectory."
    exit 0
  fi

  # 4. GUARDRAIL — stuck detection: identical failures two rounds in a row
  CURR_FAILS=$(echo "$RESULT" | grep "^FAIL")
  if [ -n "$CURR_FAILS" ] && [ "$CURR_FAILS" == "$PREV_FAILS" ]; then
    echo ""
    echo "STUCK: same failures twice in a row. Handing off to human."
    exit 2
  fi
  PREV_FAILS="$CURR_FAILS"

  # 5. FEEDBACK — what the next iteration learns from this one
  FEEDBACK="Your previous attempt failed validation with: ${CURR_FAILS}. Inspect data/detections_clean.csv to see what went wrong, then fix clean.py and rerun it."
done

echo ""
echo "Max attempts ($MAX_ATTEMPTS) reached without passing. Handing off to human."
exit 1
