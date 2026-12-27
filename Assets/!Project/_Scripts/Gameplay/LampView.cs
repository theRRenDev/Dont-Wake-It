using System.Collections;
using UnityEngine;

// Flickers the fluorescent lamp when the scene starts and when the egg cracks.
public class LampView : MonoBehaviour
{
    [SerializeField] private Light[] lights;
    [SerializeField] private Renderer tubes;
    [SerializeField] private AudioSource humSource;
    [SerializeField] private CrackChannel crackChannel;
    [Tooltip("Seconds of each step. The first step is dark, then light and dark alternate.")]
    [SerializeField] private float[] flickerSteps = { 0.8f, 0.08f, 0.25f, 0.05f, 0.4f, 0.15f, 0.1f };
    [SerializeField] private float[] crackSteps = { 0.07f, 0.05f, 0.1f };

    private void Awake()
    {
        if (tubes == null || humSource == null || crackChannel == null)
        {
            Debug.LogError("A required reference is not assigned.", this);
            enabled = false;
        }
    }

    private void OnEnable()
    {
        if (crackChannel != null) crackChannel.OnCracked += HandleCracked;
    }

    private void OnDisable()
    {
        if (crackChannel != null) crackChannel.OnCracked -= HandleCracked;
    }

    private IEnumerator Start()
    {
        yield return Flicker(flickerSteps);
        humSource.Play();
    }

    private void HandleCracked(int crackCount)
    {
        // The last crack must stay in steady light.
        if (crackCount < GameManager.MaxCracks) StartCoroutine(Flicker(crackSteps));
    }

    private IEnumerator Flicker(float[] steps)
    {
        bool isOn = false;
        foreach (float step in steps)
        {
            SetLamp(isOn);
            yield return new WaitForSeconds(step);
            isOn = !isOn;
        }

        SetLamp(true);
    }

    private void SetLamp(bool isOn)
    {
        foreach (Light lampLight in lights) lampLight.enabled = isOn;
        tubes.enabled = isOn;
    }
}
