using UnityEngine;

// Picks the next symptom without repeats or long absences.
public class SymptomPicker
{
    private const int MaxAbsence = 3;

    // Each symptom is known by the device that treats it.
    private readonly DeviceType[] _needs = { DeviceType.Heater, DeviceType.Fan, DeviceType.MusicBox };
    private readonly int[] _absences = new int[3];
    private DeviceType _lastNeed = DeviceType.None;

    public void Record(DeviceType need)
    {
        _lastNeed = need;
        for (int i = 0; i < _needs.Length; i++)
            _absences[i] = _needs[i] == need ? 0 : _absences[i] + 1;
    }

    public DeviceType PickNext()
    {
        int start = Random.Range(0, _needs.Length);
        DeviceType pick = DeviceType.None;

        for (int i = 0; i < _needs.Length; i++)
        {
            int index = (start + i) % _needs.Length;
            if (_needs[index] == _lastNeed) continue;
            if (_absences[index] >= MaxAbsence) return _needs[index];
            if (pick == DeviceType.None) pick = _needs[index];
        }

        return pick;
    }
}
