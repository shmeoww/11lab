use pyo3::prelude::*;

/// Вычисляет сумму квадратов чисел в векторе.
/// 
/// # Arguments
/// * `numbers` - Вектор целых чисел
/// 
/// # Returns
/// * Сумма квадратов всех чисел в векторе
#[pyfunction]
fn sum_squares(numbers: Vec<i64>) -> i64 {
    numbers.iter().map(|&x| x * x).sum()
}

/// Python модуль, экспортирующий функцию sum_squares
#[pymodule]
fn py_rust_app(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sum_squares, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_sum_squares_basic() {
        assert_eq!(sum_squares(vec![1, 2, 3]), 14);
        assert_eq!(sum_squares(vec![2, 4, 6]), 4 + 16 + 36);
        assert_eq!(sum_squares(vec![10]), 100);
    }

    #[test]
    fn test_sum_squares_empty() {
        assert_eq!(sum_squares(vec![]), 0);
    }

    #[test]
    fn test_sum_squares_negative() {
        assert_eq!(sum_squares(vec![-1, -2, -3]), 1 + 4 + 9);
        assert_eq!(sum_squares(vec![-5, 5]), 25 + 25);
        assert_eq!(sum_squares(vec![-4]), 16);
    }
}