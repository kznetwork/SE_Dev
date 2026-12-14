use pyo3::prelude::*;

#[pyfunction]
fn count_slow(times_ms: Vec<u64>, threshold_ms: u64) -> usize {
  times_ms.iter().filter(|&&ms| ms > threshold_ms).count()
}

#[pymodule]
fn fast_stats(m: &Bound<'_, PyModule>) -> PyResult<()> {
  m.add_function(wrap_pyfunction!(count_slow, m)?)?;
  Ok(())
}