export const EXERCISES = {
  Yoga: [
    {
      name: "Mountain Pose",
      emoji: "🧍",
      mode: "hold",
      description: "Improve balance and standing posture.",
      instructions:
        "Stand tall, keep feet grounded, level your shoulders, and lengthen your spine.",
      targetHint: "Target: Upright alignment (>= 165 deg) & level shoulders",
    },
    {
      name: "Tree Pose",
      emoji: "🌳",
      mode: "hold",
      description: "Improve balance and stability.",
      instructions:
        "Stand on one leg, place the lifted foot against your inner calf or thigh, and stay upright.",
      targetHint: "Target: Standing leg straight (>= 160 deg) & raised knee bent",
    },
    {
      name: "Warrior II",
      emoji: "⚔️",
      mode: "hold",
      description: "Build strength and improve flexibility.",
      instructions:
        "Step wide, bend your front knee near 90 degrees, and extend both arms horizontally.",
      targetHint: "Target: Front knee bent (80-125 deg) & arms extended",
    },
    {
      name: "Chair Pose",
      emoji: "🪑",
      mode: "hold",
      description: "Strengthen your legs and core.",
      instructions:
        "Bend your knees as if sitting back in a chair and reach both arms overhead.",
      targetHint: "Target: Knees bent (85-135 deg) & arms raised overhead",
    },
    {
      name: "Downward Dog",
      emoji: "🐕",
      mode: "hold",
      description: "Stretch hamstrings, shoulders, and spine.",
      instructions:
        "Press hands and heels toward the mat while lifting your hips into an inverted V shape.",
      targetHint: "Target: Hip pike (65-115 deg) with straight arms & knees",
    },
    {
      name: "Cobra Pose",
      emoji: "🐍",
      mode: "hold",
      description: "Open your chest and strengthen the lower back.",
      instructions:
        "Keep hips grounded, press through your palms, and gently lift your chest upward.",
      targetHint: "Target: Gentle back extension (115-155 deg) & lifted chest",
    },
  ],
  Fitness: [
    {
      name: "Squats",
      emoji: "🏋️",
      mode: "reps",
      description: "Strengthen your legs and glutes.",
      instructions:
        "Keep your chest lifted and lower your hips until your knees reach ~90-100 degrees.",
      targetHint: "Target: Depth < 100 deg, stand > 155 deg",
    },
    {
      name: "Lunges",
      emoji: "🦵",
      mode: "reps",
      description: "Improve leg strength and balance.",
      instructions:
        "Step forward, bend both knees comfortably, and keep your upper body straight.",
      targetHint: "Target: Lead knee < 105 deg, return > 155 deg",
    },
    {
      name: "Bicep Curls",
      emoji: "💪",
      mode: "reps",
      description: "Train your arm muscles.",
      instructions:
        "Keep elbows close to your sides and curl forearms smoothly up and down.",
      targetHint: "Target: Curl < 65 deg, extend > 150 deg",
    },
    {
      name: "Push-ups",
      emoji: "🤸",
      mode: "reps",
      description: "Build chest, shoulder, and core strength.",
      instructions:
        "Keep your body in a straight plank line, lower until elbows reach ~90 degrees, then press up.",
      targetHint: "Target: Elbow < 95 deg, press > 155 deg",
    },
    {
      name: "Shoulder Press",
      emoji: "🏋️‍♂️",
      mode: "reps",
      description: "Strengthen shoulders and upper arms.",
      instructions:
        "Start with elbows bent near shoulder level, press overhead to full extension, and lower with control.",
      targetHint: "Target: Start < 105 deg, press overhead > 155 deg",
    },
    {
      name: "Side Stretch",
      emoji: "🙆",
      mode: "hold",
      description: "Improve lateral flexibility.",
      instructions:
        "Raise one arm overhead and gently bend your upper body to the opposite side.",
      targetHint: "Target: Lateral bend (125-162 deg) & raised arm",
    },
  ],
};

export const CONNECTIONS = [
  [0, 1], [1, 2], [2, 3], [3, 7],
  [0, 4], [4, 5], [5, 6], [6, 8],
  [9, 10], [11, 12],
  [11, 13], [13, 15], [15, 17], [15, 19], [15, 21],
  [12, 14], [14, 16], [16, 18], [16, 20], [16, 22],
  [11, 23], [12, 24], [23, 24],
  [23, 25], [25, 27], [27, 29], [27, 31],
  [24, 26], [26, 28], [28, 30], [28, 32],
];

/**
 * Check whether a landmark point exists and passes the visibility confidence threshold.
 * Input:  point ({ x, y, z?, visibility? }), threshold (number, default 0.5)
 * Output: boolean
 */
export function isVisible(point, threshold = 0.5) {
  return Boolean(point && (point.visibility ?? 1) >= threshold);
}

/**
 * Smooth 33 pose landmarks across frames using an Exponential Moving Average (EMA).
 * Logic:  smoothed = previous * (1 - alpha) + current * alpha to suppress frame jitter.
 * Input:  previous (Array|null), current (Array), alpha (number in (0, 1])
 * Output: Array of smoothed landmark objects { x, y, z, visibility }
 */
export function smoothLandmarks(previous, current, alpha = 0.45) {
  if (!current || current.length === 0) return [];
  if (!previous || previous.length !== current.length) {
    return current.map((pt) => ({ ...pt }));
  }

  return current.map((pt, idx) => {
    const prev = previous[idx];
    return {
      x: prev.x * (1 - alpha) + pt.x * alpha,
      y: prev.y * (1 - alpha) + pt.y * alpha,
      z: (prev.z ?? 0) * (1 - alpha) + (pt.z ?? 0) * alpha,
      visibility: pt.visibility ?? 1,
    };
  });
}

/**
 * Compute the interior joint angle (0-180 degrees) at vertex `b` formed by segments `ba` and `bc`.
 * Logic:  Uses 3D vector dot product (acos) when `use3D` is true (worldLandmarks),
 *         or 2D `atan2` difference when using normalized screen coordinates.
 * Input:  a, b, c (landmark points), use3D (boolean)
 * Output: rounded integer angle in [0, 180]
 */
export function calculateAngle(a, b, c, use3D = false) {
  if (use3D) {
    const bax = a.x - b.x;
    const bay = a.y - b.y;
    const baz = (a.z ?? 0) - (b.z ?? 0);

    const bcx = c.x - b.x;
    const bcy = c.y - b.y;
    const bcz = (c.z ?? 0) - (b.z ?? 0);

    const magBa = Math.hypot(bax, bay, baz);
    const magBc = Math.hypot(bcx, bcy, bcz);
    if (magBa < 1e-6 || magBc < 1e-6) return 0;

    const cosine = Math.max(
      -1,
      Math.min(1, (bax * bcx + bay * bcy + baz * bcz) / (magBa * magBc))
    );
    return Math.round((Math.acos(cosine) * 180) / Math.PI);
  }

  const radians =
    Math.atan2(c.y - b.y, c.x - b.x) - Math.atan2(a.y - b.y, a.x - b.x);
  let angle = Math.abs((radians * 180) / Math.PI);
  if (angle > 180) {
    angle = 360 - angle;
  }
  return Math.round(angle);
}

function pickAngle(points, aIdx, bIdx, cIdx, use3D, screenPoints) {
  const visPoints = screenPoints || points;
  if (
    !isVisible(visPoints[aIdx]) ||
    !isVisible(visPoints[bIdx]) ||
    !isVisible(visPoints[cIdx])
  ) {
    return null;
  }
  return calculateAngle(points[aIdx], points[bIdx], points[cIdx], use3D);
}

function bestSideAngle(
  points,
  leftTriplet,
  rightTriplet,
  use3D,
  screenPoints,
  preferMin = true
) {
  const left = pickAngle(points, ...leftTriplet, use3D, screenPoints);
  const right = pickAngle(points, ...rightTriplet, use3D, screenPoints);
  if (left !== null && right !== null) {
    return preferMin ? Math.min(left, right) : Math.round((left + right) / 2);
  }
  return left !== null ? left : right;
}

/**
 * Evaluate real-time posture alignment and compute a form score + corrective cue.
 * Logic:  Measures exercise-specific joint angles (knees, hips, elbows, torso) and
 *         deducts points from 100 when alignment falls outside target thresholds.
 * Input:  exerciseName (string), anglePoints (33 landmarks), screenPoints (33 landmarks), use3D (boolean)
 * Output: { primaryAngle: number|null, formScore: number (0-100), status: "good"|"adjust"|"waiting", cue: string }
 */
export function evaluateExerciseForm(
  exerciseName,
  anglePoints,
  screenPoints,
  use3D = false
) {
  if (!anglePoints || anglePoints.length < 29) {
    return {
      primaryAngle: null,
      formScore: 0,
      status: "waiting",
      cue: "Step into the camera view so your body landmarks are visible.",
    };
  }

  const cues = [];
  let score = 100;
  let primaryAngle = null;

  if (exerciseName === "Squats") {
    const knee = bestSideAngle(
      anglePoints,
      [23, 25, 27],
      [24, 26, 28],
      use3D,
      screenPoints
    );
    const hip = bestSideAngle(
      anglePoints,
      [11, 23, 25],
      [12, 24, 26],
      use3D,
      screenPoints
    );
    primaryAngle = knee;
    if (knee === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep your hips, knees, and ankles visible.",
      };
    }
    if (knee > 115 && knee < 155) {
      score -= 20;
      cues.push("Lower your hips a bit more for deeper squat form.");
    } else if (knee <= 115) {
      cues.push("Great squat depth!");
    } else {
      cues.push("Stand tall and squat smoothly.");
    }
    if (hip !== null && hip < 60) {
      score -= 25;
      cues.push("Keep your chest lifted and back straight.");
    }
  } else if (exerciseName === "Lunges") {
    const knee = bestSideAngle(
      anglePoints,
      [23, 25, 27],
      [24, 26, 28],
      use3D,
      screenPoints
    );
    const torso = bestSideAngle(
      anglePoints,
      [11, 23, 25],
      [12, 24, 26],
      use3D,
      screenPoints
    );
    primaryAngle = knee;
    if (knee === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep your full legs visible inside the frame.",
      };
    }
    if (knee <= 110) {
      cues.push("Strong lunge depth!");
    } else if (knee < 150) {
      score -= 18;
      cues.push("Bend your lead knee slightly deeper.");
    } else {
      cues.push("Step forward and lower steadily.");
    }
    if (torso !== null && torso < 75) {
      score -= 20;
      cues.push("Keep your upper body upright.");
    }
  } else if (exerciseName === "Bicep Curls") {
    const elbow = bestSideAngle(
      anglePoints,
      [11, 13, 15],
      [12, 14, 16],
      use3D,
      screenPoints
    );
    const shoulder = bestSideAngle(
      anglePoints,
      [23, 11, 13],
      [24, 12, 14],
      use3D,
      screenPoints
    );
    primaryAngle = elbow;
    if (elbow === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep shoulders, elbows, and wrists visible.",
      };
    }
    if (shoulder !== null && shoulder > 35) {
      score -= 25;
      cues.push("Keep your elbows tucked close to your sides.");
    }
    if (elbow <= 65) {
      cues.push("Full curl contraction! Lower with control.");
    } else if (elbow >= 150) {
      cues.push("Clean full arm extension.");
    } else {
      cues.push("Curl smoothly through the full range.");
    }
  } else if (exerciseName === "Mountain Pose") {
    const torso = bestSideAngle(
      anglePoints,
      [11, 23, 27],
      [12, 24, 28],
      use3D,
      screenPoints,
      false
    );
    primaryAngle = torso;
    if (torso === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Stand in full view so shoulders, hips, and ankles are visible.",
      };
    }
    if (torso < 165) {
      score -= 30;
      cues.push("Stand taller and stack shoulders over hips.");
    }
    if (isVisible(screenPoints[11]) && isVisible(screenPoints[12])) {
      if (Math.abs(screenPoints[11].y - screenPoints[12].y) > 0.05) {
        score -= 20;
        cues.push("Relax and level both shoulders.");
      }
    }
    if (cues.length === 0) {
      cues.push("Balanced Mountain Pose alignment!");
    }
  } else if (exerciseName === "Tree Pose") {
    const leftKnee = pickAngle(anglePoints, 23, 25, 27, use3D, screenPoints);
    const rightKnee = pickAngle(anglePoints, 24, 26, 28, use3D, screenPoints);
    if (leftKnee === null || rightKnee === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep both legs visible in the camera view.",
      };
    }
    const standingKnee = Math.max(leftKnee, rightKnee);
    const liftedKnee = Math.min(leftKnee, rightKnee);
    primaryAngle = liftedKnee;
    if (standingKnee < 160) {
      score -= 25;
      cues.push("Keep your standing leg straight and steady.");
    }
    if (liftedKnee > 135) {
      score -= 30;
      cues.push("Lift one foot onto your inner calf or thigh.");
    }
    if (cues.length === 0) {
      cues.push("Great balance in Tree Pose!");
    }
  } else if (exerciseName === "Warrior II") {
    const frontKnee = bestSideAngle(
      anglePoints,
      [23, 25, 27],
      [24, 26, 28],
      use3D,
      screenPoints
    );
    const arms = bestSideAngle(
      anglePoints,
      [11, 13, 15],
      [12, 14, 16],
      use3D,
      screenPoints,
      false
    );
    primaryAngle = frontKnee;
    if (frontKnee === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Step back so your stance and arms are visible.",
      };
    }
    if (frontKnee > 130) {
      score -= 25;
      cues.push("Bend your front knee deeper toward 90 degrees.");
    }
    if (arms !== null && arms < 145) {
      score -= 20;
      cues.push("Extend both arms straight out at shoulder level.");
    }
    if (cues.length === 0) {
      cues.push("Strong Warrior II stance!");
    }
  } else if (exerciseName === "Chair Pose") {
    const knee = bestSideAngle(
      anglePoints,
      [23, 25, 27],
      [24, 26, 28],
      use3D,
      screenPoints
    );
    const armRaise = bestSideAngle(
      anglePoints,
      [23, 11, 13],
      [24, 12, 14],
      use3D,
      screenPoints,
      false
    );
    primaryAngle = knee;
    if (knee === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep your knees and raised arms visible.",
      };
    }
    if (knee > 140) {
      score -= 25;
      cues.push("Sit deeper into your knees as if sitting in a chair.");
    }
    if (armRaise !== null && armRaise < 125) {
      score -= 20;
      cues.push("Reach both arms higher overhead.");
    }
    if (cues.length === 0) {
      cues.push("Solid Chair Pose hold!");
    }
  } else if (exerciseName === "Downward Dog") {
    const hip = bestSideAngle(
      anglePoints,
      [11, 23, 27],
      [12, 24, 28],
      use3D,
      screenPoints
    );
    const knee = bestSideAngle(
      anglePoints,
      [23, 25, 27],
      [24, 26, 28],
      use3D,
      screenPoints
    );
    primaryAngle = hip;
    if (hip === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Position your side profile fully in frame for Downward Dog.",
      };
    }
    if (hip > 120 || hip < 55) {
      score -= 25;
      cues.push("Lift your hips higher to form a clean inverted V.");
    }
    if (knee !== null && knee < 145) {
      score -= 15;
      cues.push("Gently lengthen your legs and press heels back.");
    }
    if (cues.length === 0) {
      cues.push("Great Downward Dog alignment!");
    }
  } else if (exerciseName === "Cobra Pose") {
    const torso = bestSideAngle(
      anglePoints,
      [11, 23, 25],
      [12, 24, 26],
      use3D,
      screenPoints
    );
    const arm = bestSideAngle(
      anglePoints,
      [11, 13, 15],
      [12, 14, 16],
      use3D,
      screenPoints
    );
    primaryAngle = torso;
    if (torso === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Show your torso and arms from the side for Cobra Pose.",
      };
    }
    if (torso > 162) {
      score -= 25;
      cues.push("Lift your chest gently off the mat.");
    }
    if (arm !== null && arm < 125) {
      score -= 15;
      cues.push("Press through your palms and relax your shoulders.");
    }
    if (cues.length === 0) {
      cues.push("Smooth Cobra Pose back extension!");
    }
  } else if (exerciseName === "Push-ups") {
    const elbow = bestSideAngle(
      anglePoints,
      [11, 13, 15],
      [12, 14, 16],
      use3D,
      screenPoints
    );
    const bodyLine = bestSideAngle(
      anglePoints,
      [11, 23, 27],
      [12, 24, 28],
      use3D,
      screenPoints
    );
    primaryAngle = elbow;
    if (elbow === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep your arms, shoulders, and torso visible.",
      };
    }
    if (bodyLine !== null && bodyLine < 158) {
      score -= 25;
      cues.push("Keep your core tight and hips in line with your body.");
    }
    if (elbow <= 95) {
      cues.push("Great push-up depth! Press back up.");
    } else if (elbow < 150) {
      score -= 15;
      cues.push("Lower your chest closer to the floor.");
    } else {
      cues.push("Strong plank top position.");
    }
  } else if (exerciseName === "Shoulder Press") {
    const elbow = bestSideAngle(
      anglePoints,
      [11, 13, 15],
      [12, 14, 16],
      use3D,
      screenPoints
    );
    primaryAngle = elbow;
    if (elbow === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep your shoulders, elbows, and wrists in view.",
      };
    }
    const leftOverhead =
      isVisible(screenPoints[15]) &&
      isVisible(screenPoints[11]) &&
      screenPoints[15].y < screenPoints[11].y;
    const rightOverhead =
      isVisible(screenPoints[16]) &&
      isVisible(screenPoints[12]) &&
      screenPoints[16].y < screenPoints[12].y;

    if (!leftOverhead && !rightOverhead) {
      score -= 20;
      cues.push("Keep your hands raised near or above shoulder level.");
    } else if (elbow >= 155) {
      cues.push("Full overhead lockout! Lower with control.");
    } else if (elbow <= 105) {
      cues.push("Ready position — press smoothly overhead.");
    } else {
      cues.push("Keep pressing steadily upward.");
    }
  } else if (exerciseName === "Side Stretch") {
    const sideAngle = bestSideAngle(
      anglePoints,
      [11, 23, 27],
      [12, 24, 28],
      use3D,
      screenPoints
    );
    const armRaise = bestSideAngle(
      anglePoints,
      [23, 11, 13],
      [24, 12, 14],
      use3D,
      screenPoints,
      false
    );
    primaryAngle = sideAngle;
    if (sideAngle === null) {
      return {
        primaryAngle: null,
        formScore: 0,
        status: "waiting",
        cue: "Keep your torso and raised arm visible.",
      };
    }
    if (sideAngle > 165) {
      score -= 25;
      cues.push("Gently lean your torso sideways into the stretch.");
    }
    if (armRaise !== null && armRaise < 120) {
      score -= 20;
      cues.push("Lift your overhead arm higher.");
    }
    if (cues.length === 0) {
      cues.push("Smooth Side Stretch alignment!");
    }
  }

  score = Math.max(0, Math.min(100, score));
  return {
    primaryAngle,
    formScore: score,
    status: score >= 75 ? "good" : "adjust",
    cue: cues.join(" "),
  };
}
