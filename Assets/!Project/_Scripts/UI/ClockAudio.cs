using UnityEngine;

// Plays a quiet tick or tock each time the clock loses a second.
[RequireComponent(typeof(AudioSource))]
public class ClockAudio : MonoBehaviour
{
    [SerializeField] private GameManager gameManager;
    [SerializeField] private AudioClip tickClip;
    [SerializeField] private AudioClip tockClip;

    private AudioSource _audioSource;
    private int _lastSecond;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();

        if (gameManager == null || tickClip == null || tockClip == null)
        {
            Debug.LogError("A required reference is not assigned.", this);
            enabled = false;
        }
    }

    private void Update()
    {
        if (gameManager.State != GameState.Playing) return;

        int second = Mathf.CeilToInt(gameManager.RemainingTime);
        if (second == _lastSecond) return;

        _lastSecond = second;
        _audioSource.PlayOneShot(second % 2 == 0 ? tickClip : tockClip);
    }
}
