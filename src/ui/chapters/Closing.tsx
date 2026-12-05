/** Closing screen: the three contributions, one line each, and the repository placeholder. */
export function Closing() {
  return (
    <>
      <ol className="contribs">
        <li>
          <span>Weighted conformal intervals that stay calibrated on a test set selected differently from the training data.</span>
        </li>
        <li>
          <span>A measured sensitivity of that calibration to errors in the covariances behind every risk label.</span>
        </li>
        <li>
          <span>Evidence that, at a fixed alert budget, intervals do not change which events get flagged: the ranking does.</span>
        </li>
      </ol>
      <div className="repo">
        <div className="qr-slot" aria-label="QR code placeholder">
          QR
        </div>
        <div>
          <p className="repo-label">Code and data release</p>
          <p className="repo-link mono">link added at submission</p>
        </div>
      </div>
    </>
  )
}
